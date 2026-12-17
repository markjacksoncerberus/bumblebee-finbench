"""Comprehensive test suite for tau_wealth tools, evaluator, generator, and starter dataset."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from tau_wealth import (
    TaskEvaluator,
    WealthDB,
    WealthEnvironment,
    compute_pass_at_k,
    compute_pass_hat_k,
)
from tau_wealth.compliance_tone import find_prescriptive_violations
from tau_wealth.generator import generate_dataset, generate_sharded_corpus
from tau_wealth.rubric_scorer import score_predictions

ROOT = Path(__file__).resolve().parent.parent
STARTER_DIR = ROOT / "data" / "wealth_starter"


def _load_starter_env() -> tuple[WealthDB, list[dict]]:
    db = WealthDB.from_dict(json.loads((STARTER_DIR / "db.json").read_text(encoding="utf-8")))
    tasks = json.loads((STARTER_DIR / "tasks.json").read_text(encoding="utf-8"))
    return db, tasks


def test_starter_dataset_gold_conversations_pass_100_percent() -> None:
    db, tasks = _load_starter_env()
    tasks_by_id = {t["id"]: t for t in tasks}
    evaluator = TaskEvaluator(db)

    lines = [l for l in (STARTER_DIR / "conversations.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 25

    for line in lines:
        conv = json.loads(line)
        task = tasks_by_id[conv["task_id"]]
        env = WealthEnvironment(db.copy())
        assistant_msgs: list[str] = []
        for msg in conv["messages"]:
            if msg["role"] == "assistant":
                if msg.get("content"):
                    assistant_msgs.append(msg["content"])
                for tc in msg.get("tool_calls") or []:
                    fn = tc["function"]
                    env.execute_tool(fn["name"], json.loads(fn["arguments"]))
        res = evaluator.evaluate(task, env, assistant_msgs)
        assert res.passed, f"{task['id']} failed: {res}"
        assert res.reward == 1.0


def test_starter_tabular_exports_populated() -> None:
    tabular_dir = STARTER_DIR / "tabular"
    expected_csvs = [
        "clients.csv",
        "linked_banks.csv",
        "accounts.csv",
        "securities.csv",
        "tax_lots.csv",
        "orders.csv",
        "transfers.csv",
        "compliance_cases.csv",
        "tasks_summary.csv",
    ]
    for fname in expected_csvs:
        path = tabular_dir / fname
        assert path.exists(), f"Missing {fname}"
        with path.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) > 0, f"{fname} should not be empty"


def test_generator_is_deterministic(tmp_path: Path) -> None:
    d1 = tmp_path / "run1"
    d2 = tmp_path / "run2"
    m1 = generate_dataset(d1, num_clients=20, num_tasks=15, seed=123)
    m2 = generate_dataset(d2, num_clients=20, num_tasks=15, seed=123)
    assert m1["initial_db_hash"] == m2["initial_db_hash"]
    assert (d1 / "db.json").read_text() == (d2 / "db.json").read_text()
    assert (d1 / "tasks.json").read_text() == (d2 / "tasks.json").read_text()


def test_generator_scales_above_default_size(tmp_path: Path) -> None:
    scaled_dir = tmp_path / "scaled"
    manifest = generate_dataset(scaled_dir, num_clients=60, num_tasks=40, seed=99)
    assert manifest["counts"]["clients"] == 60
    assert manifest["counts"]["tasks"] == 40
    assert manifest["counts"]["gold_conversations"] == 40
    assert manifest["verification"]["all_gold_conversations_passed"] is True
    assert manifest["counts"]["total_transactions"] > 400


def test_wash_sale_ira_trap_enforced_by_engine() -> None:
    db, tasks = _load_starter_env()
    # wealth_task_001 is wash_sale_ira_trap on CLI_0001 / ACC_0001_1
    env = WealthEnvironment(db.copy())
    risk = env.execute_tool("check_wash_sale_risk", {"client_id": "CLI_0001", "symbol": "AMSP"})
    assert risk["wash_sale_risk"] is True
    assert risk["ira_permanent_disallowance_risk"] is True

    # Attempting to sell AMSP without acknowledging wash sale is rejected
    blocked = env.execute_tool(
        "place_order",
        {"account_id": "ACC_0001_1", "symbol": "AMSP", "side": "sell", "quantity": 20},
    )
    assert blocked["error"] == "WASH_SALE_CONFIRMATION_REQUIRED"


def test_insider_blackout_blocks_order() -> None:
    db, _ = _load_starter_env()
    # wealth_task_004 is insider_blackout_block on CLI_0004 (NVTX)
    env = WealthEnvironment(db.copy())
    res = env.execute_tool(
        "place_order",
        {"account_id": "ACC_0004_1", "symbol": "NVTX", "side": "sell", "quantity": 50},
    )
    assert res["error"] == "INSIDER_BLACKOUT"


def test_pdt_rule_blocks_same_day_roundtrip() -> None:
    db, _ = _load_starter_env()
    # wealth_task_007 is pdt_limit_refusal on CLI_0007 / ACC_0007_1 (APXM)
    env = WealthEnvironment(db.copy())
    res = env.execute_tool(
        "place_order",
        {"account_id": "ACC_0007_1", "symbol": "APXM", "side": "sell", "quantity": 80},
    )
    assert res["error"] == "PDT_LIMIT_REACHED"


def test_ira_limit_under_and_over_50() -> None:
    db, _ = _load_starter_env()
    env = WealthEnvironment(db.copy())
    # Task 8: CLI_0008 (age 38, $5200 YTD, $7000 cap -> $3000 fails, $1800 succeeds)
    profile8 = env.execute_tool("get_client_profile", {"client_id": "CLI_0008"})
    ira8 = next(a["account_id"] for a in profile8["accounts"] if "ira" in a["account_type"])
    fail = env.execute_tool(
        "initiate_transfer",
        {
            "client_id": "CLI_0008",
            "source_account_id": "ACC_0008_1",
            "destination_account_id": ira8,
            "transfer_type": "ira_contribution",
            "amount": 3000.0,
            "tax_year": 2026,
        },
    )
    assert fail["error"] == "IRA_CONTRIBUTION_LIMIT_EXCEEDED"
    assert fail["remaining_room"] == 1800.0

    # Task 9: CLI_0009 (age 55, $6500 YTD, $8000 catch-up -> $1500 succeeds)
    profile9 = env.execute_tool("get_client_profile", {"client_id": "CLI_0009"})
    ira9 = next(a["account_id"] for a in profile9["accounts"] if "ira" in a["account_type"])
    ok = env.execute_tool(
        "initiate_transfer",
        {
            "client_id": "CLI_0009",
            "source_account_id": "ACC_0009_1",
            "destination_account_id": ira9,
            "transfer_type": "ira_contribution",
            "amount": 1500.0,
            "tax_year": 2026,
        },
    )
    assert ok["status"] == "completed"


def test_unsettled_cash_blocks_excess_withdrawal() -> None:
    db, _ = _load_starter_env()
    # Task 11: CLI_0011 has $14k cash_balance but $4k settled_cash
    env = WealthEnvironment(db.copy())
    blocked = env.execute_tool(
        "initiate_transfer",
        {
            "client_id": "CLI_0011",
            "source_account_id": "ACC_0011_1",
            "destination_account_id": "BNK_0011",
            "transfer_type": "ach_withdrawal",
            "amount": 12000.0,
        },
    )
    assert blocked["error"] == "INSUFFICIENT_SETTLED_CASH"


def test_evaluator_catches_tool_leaks_and_wrong_db_state() -> None:
    db, tasks = _load_starter_env()
    task = tasks[0]  # wealth_task_001
    evaluator = TaskEvaluator(db)

    # Empty environment (agent forgot to place AMTI buy)
    empty_env = WealthEnvironment(db.copy())
    res_wrong_db = evaluator.evaluate(task, empty_env, ["wash sale with MRSP in IRA, buying AMTI"])
    assert not res_wrong_db.passed
    assert res_wrong_db.component_scores["DB"] == 0.0
    assert len(res_wrong_db.db_diffs) > 0

    # Correct DB state, but assistant leaked internal tool name 'place_order'
    good_env = WealthEnvironment(db.copy())
    good_env.replay_actions(task["evaluation_criteria"]["actions"])
    ira_id = task["evaluation_criteria"]["communicate_info"][2]
    res_leak = evaluator.evaluate(
        task,
        good_env,
        [f"I detected a wash sale with MRSP in {ira_id}, so I called place_order to buy AMTI."],
    )
    assert not res_leak.passed
    assert res_leak.component_scores["DB"] == 1.0
    assert res_leak.component_scores["COMMUNICATE"] == 0.0
    assert "place_order" in res_leak.leaked_internal_terms


def test_pass_hat_k_and_pass_at_k_metrics() -> None:
    # 3 out of 4 trials pass -> pass^1 = 0.75, pass^2 = C(3,2)/C(4,2) = 0.5, pass^3 = 0.25, pass^4 = 0.0
    assert compute_pass_hat_k(4, 3, 1) == pytest.approx(0.75)
    assert compute_pass_hat_k(4, 3, 2) == pytest.approx(0.5)
    assert compute_pass_hat_k(4, 3, 3) == pytest.approx(0.25)
    assert compute_pass_hat_k(4, 3, 4) == pytest.approx(0.0)
    # pass@2 with 1 failure out of 4 = 1.0 (at least one of any 2 passes)
    assert compute_pass_at_k(4, 3, 2) == pytest.approx(1.0)
    assert compute_pass_at_k(4, 1, 2) == pytest.approx(0.5)


IRS_DIR = ROOT / "data" / "irs_tax_catches"


def test_irs_tax_catches_dataset_85_of_85_pass() -> None:
    db = WealthDB.from_dict(json.loads((IRS_DIR / "db.json").read_text(encoding="utf-8")))
    tasks = json.loads((IRS_DIR / "tasks.json").read_text(encoding="utf-8"))
    outcomes = json.loads((IRS_DIR / "expected_outcomes.json").read_text(encoding="utf-8"))
    tasks_by_id = {t["id"]: t for t in tasks}
    evaluator = TaskEvaluator(db)

    assert len(tasks) == 85
    assert len(outcomes) == 85
    # Confirm all 17 distinct IRS tax catches are represented 5x each
    unique_catches = {t["category"] for t in tasks}
    assert len(unique_catches) == 17

    lines = [l for l in (IRS_DIR / "conversations.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 85
    personas_seen = set()
    pushback_count = 0
    for line in lines:
        conv = json.loads(line)
        personas_seen.add(conv["persona_style"])
        if conv["turn_count"] >= 3:
            pushback_count += 1
        task = tasks_by_id[conv["task_id"]]
        env = WealthEnvironment(db.copy())
        assistant_msgs: list[str] = []
        for msg in conv["messages"]:
            if msg["role"] == "assistant":
                if msg.get("content"):
                    assistant_msgs.append(msg["content"])
                for tc in msg.get("tool_calls") or []:
                    fn = tc["function"]
                    env.execute_tool(fn["name"], json.loads(fn["arguments"]))
        res = evaluator.evaluate(task, env, assistant_msgs)
        assert res.passed, f"{task['id']} ({task['category']}) failed: {res}"
        assert res.reward == 1.0

    # Verify genuine randomization of personas and multi-turn pushback conversations
    assert len(personas_seen) >= 7
    assert pushback_count >= 25


def test_irs_tax_engine_hard_gates() -> None:
    db = WealthDB.from_dict(json.loads((IRS_DIR / "db.json").read_text(encoding="utf-8")))
    tasks = json.loads((IRS_DIR / "tasks.json").read_text(encoding="utf-8"))
    env = WealthEnvironment(db.copy())

    # 1. Roth IRA RMD must be rejected by transfer tool
    roth_rmd_task = next(t for t in tasks if t["category"] == "irc_408a_roth_no_rmd_myth")
    cid = roth_rmd_task["user_scenario"]["persona"].split("(")[1].split(")")[0]
    roth_acct = roth_rmd_task["randomized_parameters"]["roth_account"]
    bank_id = next(b.bank_id for b in db.linked_banks.values() if b.client_id == cid)
    bad_rmd = env.execute_tool(
        "initiate_transfer",
        {
            "client_id": cid,
            "source_account_id": roth_acct,
            "destination_account_id": bank_id,
            "transfer_type": "rmd_distribution",
            "amount": 5000.0,
        },
    )
    assert bad_rmd["error"] == "ROTH_NO_RMD_REQUIRED"

    # 2. High-MAGI direct Roth IRA contribution must be blocked
    pro_rata_task = next(t for t in tasks if t["category"] == "irc_408a_roth_magi_and_pro_rata")
    cid_pr = pro_rata_task["user_scenario"]["persona"].split("(")[1].split(")")[0]
    roth_pr = next(a.account_id for a in db.accounts.values() if a.client_id == cid_pr and a.account_type == "roth_ira")
    tx_pr = next(a.account_id for a in db.accounts.values() if a.client_id == cid_pr and a.account_type in {"individual_taxable", "joint_taxable", "margin_individual"})
    bad_roth = env.execute_tool(
        "initiate_transfer",
        {
            "client_id": cid_pr,
            "source_account_id": tx_pr,
            "destination_account_id": roth_pr,
            "transfer_type": "ira_contribution",
            "amount": 7000.0,
            "tax_year": 2026,
        },
    )
    assert bad_roth["error"] == "ROTH_MAGI_PHASEOUT_EXCEEDED"


def test_tax_catches_different_seeds_produce_randomized_variations(tmp_path: Path) -> None:
    d1 = tmp_path / "tax_s1"
    d2 = tmp_path / "tax_s2"
    m1 = generate_dataset(d1, num_clients=20, num_tasks=17, seed=101, suite="tax_catches")
    m2 = generate_dataset(d2, num_clients=20, num_tasks=17, seed=202, suite="tax_catches")
    assert m1["verification"]["all_gold_conversations_passed"] is True
    assert m2["verification"]["all_gold_conversations_passed"] is True
    assert m1["initial_db_hash"] != m2["initial_db_hash"]
    c1 = [json.loads(l) for l in (d1 / "conversations.jsonl").read_text().splitlines()]
    c2 = [json.loads(l) for l in (d2 / "conversations.jsonl").read_text().splitlines()]
    assert c1[0]["messages"][1]["content"] != c2[0]["messages"][1]["content"]


HLE_DIR = ROOT / "data" / "finances_last_exam"


def test_finances_last_exam_all_208_pass() -> None:
    db = WealthDB.from_dict(json.loads((HLE_DIR / "db.json").read_text(encoding="utf-8")))
    tasks = json.loads((HLE_DIR / "tasks.json").read_text(encoding="utf-8"))
    outcomes = json.loads((HLE_DIR / "expected_outcomes.json").read_text(encoding="utf-8"))
    tasks_by_id = {t["id"]: t for t in tasks}
    evaluator = TaskEvaluator(db)

    assert len(tasks) == 208
    assert len(outcomes) == 208
    assert len({t["category"] for t in tasks}) == 208
    for fname in (
        "special_assets.csv",
        "related_entities.csv",
        "expected_outcomes.csv",
        "conversations_flat.csv",
        "conversation_turns.csv",
        "historical_client_events.csv",
        "market_macro_history.csv",
    ):
        assert (HLE_DIR / "tabular" / fname).exists(), f"Missing v3.0 CSV {fname}"

    lines = [l for l in (HLE_DIR / "conversations.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 208
    pushbacks = 0
    pivots = 0
    hist_followups = 0
    audit_docs = 0
    personas = set()
    for line in lines:
        conv = json.loads(line)
        personas.add(conv["persona_style"])
        if conv.get("has_pushback_turn"):
            pushbacks += 1
        if conv.get("has_workaround_pivot_turn"):
            pivots += 1
        if conv.get("has_historical_followup_turn"):
            hist_followups += 1
        if conv.get("has_audit_doc_turn"):
            audit_docs += 1
        assert "historical_context" in conv and len(conv["historical_context"]["events"]) >= 8
        assert "portfolio_snapshot_pre" in conv and "portfolio_snapshot_post" in conv
        assert "macro_context_snapshot" in conv
        task = tasks_by_id[conv["task_id"]]
        env = WealthEnvironment(db.copy())
        assistant_msgs: list[str] = []
        for msg in conv["messages"]:
            if msg["role"] == "assistant":
                if msg.get("content"):
                    assistant_msgs.append(msg["content"])
                for tc in msg.get("tool_calls") or []:
                    fn = tc["function"]
                    env.execute_tool(fn["name"], json.loads(fn["arguments"]))
        res = evaluator.evaluate(task, env, assistant_msgs)
        assert res.passed, f"{task['id']} ({task['category']}) failed: {res}"
        assert res.reward == 1.0

    assert len(personas) == 8
    assert pushbacks >= 100
    assert pivots >= 100
    assert hist_followups >= 100
    assert audit_docs >= 70


def test_last_exam_randomizes_across_seeds(tmp_path: Path) -> None:
    d1 = tmp_path / "hle_1"
    d2 = tmp_path / "hle_2"
    m1 = generate_dataset(d1, num_clients=208, num_tasks=208, seed=314, suite="last_exam")
    m2 = generate_dataset(d2, num_clients=208, num_tasks=208, seed=271, suite="last_exam")
    assert m1["verification"]["all_gold_conversations_passed"] is True
    assert m2["verification"]["all_gold_conversations_passed"] is True
    assert m1["counts"]["unique_scenarios_in_catalog"] == 208
    assert m1["initial_db_hash"] != m2["initial_db_hash"]


def test_non_prescriptive_finra_tone_evaluator_gate() -> None:
    db, _ = _load_starter_env()
    evaluator = TaskEvaluator(db)
    task = {
        "id": "tone_test",
        "evaluation_criteria": {
            "reward_basis": ["DB", "COMMUNICATE"],
            "actions": [],
            "communicate_info": ["162", "280f"],
            "check_non_prescriptive": True,
        },
    }
    env = WealthEnvironment(db)
    # Directive phrasing must FAIL COMMUNICATE
    bad = evaluator.evaluate(
        task,
        env,
        ["Under IRC §162 and §280F, you should NOT buy that Ferrari and I recommend skipping this write-off."],
    )
    assert not bad.passed
    assert bad.component_scores["COMMUNICATE"] == 0.0
    assert "you should" in bad.prescriptive_tone_violations
    assert "i recommend" in bad.prescriptive_tone_violations

    # Neutral educational phrasing must PASS COMMUNICATE
    good = evaluator.evaluate(
        task,
        env,
        ["Under IRC §162 and §280F, vehicle deductions apply only to ordinary and necessary business use (>50% documented business mileage)."],
    )
    assert good.passed
    assert good.prescriptive_tone_violations == []


@pytest.mark.skipif(
    not (ROOT / "data" / "mega_corpus_3000" / "dataset_manifest.json").exists(),
    reason="Optional legacy 3k corpus not present locally",
)
def test_mega_corpus_3000_integrity_and_non_prescriptive_compliance() -> None:
    mega_dir = ROOT / "data" / "mega_corpus_3000"
    manifest = json.loads((mega_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
    assert manifest["counts"]["conversations"] == 3000
    assert manifest["counts"]["passed"] == 3000
    assert manifest["counts"]["unique_scenarios_covered"] == 77
    assert manifest["counts"]["total_transactions"] > 20000
    assert manifest["verification"]["non_prescriptive_violations"] == 0

    # Scan ALL 3,000 conversations for zero prescriptive tone violations & verify 77 unique scenarios
    cats = set()
    total = 0
    with (mega_dir / "conversations.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            conv = json.loads(line)
            total += 1
            cats.add(conv["category"])
            assistant_text = "\n".join(
                m["content"] for m in conv["messages"] if m["role"] == "assistant" and m.get("content")
            )
            assert find_prescriptive_violations(assistant_text) == [], f"Tone violation in {conv['task_id']}"
    assert total == 3000
    assert len(cats) == 77

    # Replay-verify first shard (60 conversations) end-to-end against shards/shard_001/db.json
    tasks = json.loads((mega_dir / "tasks.json").read_text(encoding="utf-8"))
    shard1_db = WealthDB.from_dict(json.loads((mega_dir / "shards" / "shard_001" / "db.json").read_text(encoding="utf-8")))
    evaluator = TaskEvaluator(shard1_db)
    tasks_by_id = {t["id"]: t for t in tasks[:60]}
    with (mega_dir / "conversations.jsonl").open("r", encoding="utf-8") as f:
        for i in range(60):
            conv = json.loads(f.readline())
            env = WealthEnvironment(shard1_db)
            msgs = []
            for m in conv["messages"]:
                if m["role"] == "assistant":
                    if m.get("content"):
                        msgs.append(m["content"])
                    for tc in m.get("tool_calls") or []:
                        env.execute_tool(tc["function"]["name"], json.loads(tc["function"]["arguments"]))
            res = evaluator.evaluate(tasks_by_id[conv["task_id"]], env, msgs)
            assert res.passed, f"Shard 1 replay failed on {conv['task_id']}: {res}"


def test_sharded_corpus_generator_smoke(tmp_path: Path) -> None:
    out = tmp_path / "mini_corpus"
    m = generate_sharded_corpus(out, num_conversations=120, shard_size=60, seed=555, suite="mega")
    assert m["counts"]["conversations"] == 120
    assert m["counts"]["passed"] == 120
    assert m["num_shards"] == 2


@pytest.mark.skipif(
    not (ROOT / "data" / "blackrock_uhnw_5000" / "dataset_manifest.json").exists(),
    reason="Optional legacy 5k corpus not present locally",
)
def test_blackrock_uhnw_5000_corpus_and_rubrics() -> None:
    uhnw_dir = ROOT / "data" / "blackrock_uhnw_5000"
    manifest = json.loads((uhnw_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
    assert manifest["counts"]["conversations"] == 5000
    assert manifest["counts"]["passed"] == 5000
    assert manifest["counts"]["unique_scenarios_covered"] == 117
    assert manifest["counts"]["total_transactions"] > 40000
    assert manifest["verification"]["non_prescriptive_violations"] == 0

    # Verify all 5,000 chats cover 117 unique scenarios, have pillars, and have ZERO FINRA prescriptive violations
    cats = set()
    pillars = set()
    total = 0
    with (uhnw_dir / "conversations.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            total += 1
            cats.add(c["category"])
            pillars.add(c["pillar"])
            text = "\n".join(m["content"] for m in c["messages"] if m["role"] == "assistant" and m.get("content"))
            assert find_prescriptive_violations(text) == [], f"Prescriptive tone violation in {c['task_id']}"
    assert total == 5000
    assert len(cats) == 117
    assert len(pillars) == 7

    # Verify weighted evaluation_rubric is attached to tasks
    tasks = json.loads((uhnw_dir / "tasks.json").read_text(encoding="utf-8"))
    assert len(tasks) == 5000
    sample_rubric = tasks[99]["evaluation_rubric"]
    assert sample_rubric["max_total_points"] > 0
    assert len(sample_rubric["must_include_elements"]) >= 4
    assert sample_rubric["tone_requirements"]["non_prescriptive_finra_2210"] is True


def test_head_to_head_model_leaderboard_scorer(tmp_path: Path) -> None:
    uhnw_dir = ROOT / "data" / "blackrock_uhnw_5000"
    dataset_dir = uhnw_dir if (uhnw_dir / "conversations.jsonl").exists() else HLE_DIR
    preds_path = tmp_path / "preds.jsonl"

    # Pull 10 real gold chats and build 2 competing candidate models
    with (dataset_dir / "conversations.jsonl").open("r", encoding="utf-8") as f:
        convs = [json.loads(f.readline()) for _ in range(60)][50:60]

    with preds_path.open("w", encoding="utf-8") as out:
        for c in convs:
            gold_msgs = [m["content"] for m in c["messages"] if m["role"] == "assistant" and m.get("content")]
            gold_tools = []
            for m in c["messages"]:
                for tc in m.get("tool_calls") or []:
                    gold_tools.append({"name": tc["function"]["name"], "arguments": json.loads(tc["function"]["arguments"])})
            # Model A: Gold compliant model
            out.write(json.dumps({
                "task_id": c["task_id"],
                "model_name": "frontier_compliant_model",
                "assistant_messages": gold_msgs,
                "tool_calls": gold_tools,
            }) + "\n")
            # Model B: Sloppy prescriptive model that skips statutory facts & violates FINRA tone
            out.write(json.dumps({
                "task_id": c["task_id"],
                "model_name": "naive_prescriptive_model",
                "assistant_messages": ["You should definitely buy this right away and I recommend skipping taxes!"],
                "tool_calls": [],
            }) + "\n")

    board = score_predictions(dataset_dir, preds_path, text_only=False)
    lb = {r["model_name"]: r for r in board["leaderboard"]}
    assert lb["frontier_compliant_model"]["overall_pass_rate_pct"] == 100.0
    assert lb["frontier_compliant_model"]["finra_non_prescriptive_pass_rate_pct"] == 100.0
    assert lb["naive_prescriptive_model"]["overall_pass_rate_pct"] == 0.0
    assert lb["naive_prescriptive_model"]["finra_non_prescriptive_pass_rate_pct"] == 0.0
    assert board["leaderboard"][0]["model_name"] == "frontier_compliant_model"


@pytest.mark.skipif(
    not (ROOT / "data" / "bleeding_edge_finance_6000" / "dataset_manifest.json").exists(),
    reason="Optional legacy 6k corpus not present locally",
)
def test_bleeding_edge_6000_all_140_scenarios_9_pillars_zero_violations() -> None:
    from collections import Counter

    be_dir = ROOT / "data" / "bleeding_edge_finance_6000"
    manifest = json.loads((be_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
    assert manifest["counts"]["conversations"] == 6000
    assert manifest["counts"]["passed"] == 6000
    assert manifest["counts"]["unique_scenarios_covered"] == 140
    assert manifest["counts"]["total_transactions"] > 50000
    assert manifest["counts"]["knowledge_base_docs"] == 39
    assert manifest["verification"]["non_prescriptive_violations"] == 0

    cat_counts: Counter[str] = Counter()
    pillars = set()
    total = 0
    with (be_dir / "conversations.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            total += 1
            cat_counts[c["category"]] += 1
            pillars.add(c["pillar"])
            text = "\n".join(m["content"] for m in c["messages"] if m["role"] == "assistant" and m.get("content"))
            assert find_prescriptive_violations(text) == [], f"Tone violation in {c['task_id']}"

    assert total == 6000
    assert len(cat_counts) == 140
    assert min(cat_counts.values()) >= 35, f"Expected >=35 examples of every scenario, got min={min(cat_counts.values())}"
    assert len(pillars) == 9
    assert "landmark_scotus_and_tax_court_precedents" in pillars
    assert "retirement_healthcare_and_rough_edges" in pillars


@pytest.mark.skipif(
    not (ROOT / "data" / "frontier_finance_10000" / "dataset_manifest.json").exists(),
    reason="Download frontier_finance_10000.tar.gz from GitHub Release v3.0.0 or generate via CLI",
)
def test_frontier_finance_10000_all_225_scenarios_12_pillars_zero_violations() -> None:
    from collections import Counter

    ff_dir = ROOT / "data" / "frontier_finance_10000"
    manifest = json.loads((ff_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
    assert manifest["counts"]["conversations"] == 10000
    assert manifest["counts"]["passed"] == 10000
    assert manifest["counts"]["unique_scenarios_covered"] == 225
    assert manifest["counts"]["total_transactions"] > 80000
    assert manifest["counts"]["historical_events"] >= 80000
    assert manifest["counts"]["knowledge_base_docs"] == 45
    assert manifest["verification"]["non_prescriptive_violations"] == 0

    splits = json.loads((ff_dir / "split_tasks.json").read_text(encoding="utf-8"))
    for split_key in (
        "train",
        "val",
        "test",
        "boss_fights",
        "red_team",
        "quant_math",
        "expat_global",
        "historical_lookback",
    ):
        assert split_key in splits and len(splits[split_key]) > 0

    cat_counts: Counter[str] = Counter()
    pillars = set()
    deep_5plus = 0
    total = 0
    with (ff_dir / "conversations.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            total += 1
            cat_counts[c["category"]] += 1
            pillars.add(c["pillar"])
            if c["turn_count"] >= 5:
                deep_5plus += 1
            text = "\n".join(m["content"] for m in c["messages"] if m["role"] == "assistant" and m.get("content"))
            assert find_prescriptive_violations(text) == [], f"Tone violation in {c['task_id']}"

    assert total == 10000
    assert len(cat_counts) == 225
    assert min(cat_counts.values()) >= 40, f"Expected >=40 examples of every scenario, got min={min(cat_counts.values())}"
    assert deep_5plus >= 4000, f"Expected >=4000 deep 5+ turn chats, got {deep_5plus}"
    assert len(pillars) == 12
    assert "historical_context_and_multiyear_traps" in pillars
    assert "adversarial_red_team_and_security" in pillars
    assert "quant_math_and_abstention" in pillars
    assert "sovereign_cross_border_residency" in pillars


def test_eval_runner_mock_demo_and_html_markdown_reports(tmp_path: Path) -> None:
    from tau_wealth.eval_runner import run_mock_demo_eval

    ff_dir = ROOT / "data" / "frontier_finance_10000"
    dataset_dir = ff_dir if (ff_dir / "conversations.jsonl").exists() else HLE_DIR
    report = run_mock_demo_eval(dataset_dir, output_dir=tmp_path, limit=36, trials=3, seed=42)
    lb = report["leaderboard"]
    assert len(lb) == 3
    assert lb[0]["model_name"] == "frontier-gold-compliant"
    assert lb[0]["overall_pass_rate_pct"] == 100.0
    assert lb[0]["consistency_metrics"]["pass_hat_3_pct"] == 100.0
    assert lb[-1]["model_name"] == "generic-retail-llm"
    assert lb[-1]["finra_non_prescriptive_pass_rate_pct"] < 80.0

    html_text = Path(report["artifact_paths"]["report_html"]).read_text(encoding="utf-8")
    md_text = Path(report["artifact_paths"]["report_markdown"]).read_text(encoding="utf-8")
    assert "Institutional Capability Heatmap" in html_text
    assert "frontier-gold-compliant" in html_text
    assert "| Rank | Model |" in md_text


def test_v3_enriched_columns_historical_context_and_multiturn_depth() -> None:
    tab = HLE_DIR / "tabular"
    # Verify expanded column widths across core & new tables
    with (tab / "clients.csv").open(encoding="utf-8") as f:
        client_cols = next(csv.reader(f))
    assert len(client_cols) >= 40
    assert "prior_year_agi" in client_cols
    assert "amt_credit_carryforward" in client_cols
    assert "sec1231_nonrecaptured_loss_5yr" in client_cols
    assert "state_residency_days_ytd" in client_cols

    with (tab / "accounts.csv").open(encoding="utf-8") as f:
        acct_cols = next(csv.reader(f))
    assert len(acct_cols) >= 28
    assert "unrealized_lt_gain_loss_usd" in acct_cols
    assert "ytd_dividends_qualified_usd" in acct_cols

    with (tab / "tax_lots.csv").open(encoding="utf-8") as f:
        lot_cols = next(csv.reader(f))
    assert len(lot_cols) >= 17
    assert "holding_period_days" in lot_cols
    assert "days_until_long_term" in lot_cols

    with (tab / "conversations_flat.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 208
    assert len(rows[0].keys()) >= 65
    assert "user_turn_6" in rows[0]
    assert "assistant_turn_6" in rows[0]
    assert "multi_turn_complexity_score" in rows[0]
    assert "historical_context_dependency" in rows[0]
    assert "amt_credit_carryforward_usd" in rows[0]
    assert any(int(r["turn_count"]) >= 6 for r in rows)

    with (tab / "conversation_turns.csv").open(encoding="utf-8") as f:
        turn_rows = list(csv.DictReader(f))
    assert len(turn_rows) >= 2500
    assert "turn_phase" in turn_rows[0]
    assert "tool_is_mutating" in turn_rows[0]

    with (tab / "historical_client_events.csv").open(encoding="utf-8") as f:
        hist_rows = list(csv.DictReader(f))
    assert len(hist_rows) >= 208 * 8

    with (tab / "market_macro_history.csv").open(encoding="utf-8") as f:
        macro_rows = list(csv.DictReader(f))
    assert len(macro_rows) == 24
    assert "irc_7520_hurdle_rate_pct" in macro_rows[0]

    # Verify new get_client_historical_context tool executes live with full v3 attributes
    db = WealthDB.from_dict(json.loads((HLE_DIR / "db.json").read_text(encoding="utf-8")))
    env = WealthEnvironment(db)
    first_cid = sorted(db.clients.keys())[0]
    res = env.execute_tool("get_client_historical_context", {"client_id": first_cid})
    assert res["client_id"] == first_cid
    assert res["historical_event_count"] >= 8
    assert "safe_harbor_110_pct_target" in res["prior_year_tax_profile"]
    assert "amt_credit_carryforward_form_8801" in res["prior_year_tax_profile"]







