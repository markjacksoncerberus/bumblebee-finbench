"""tau2-bench compatible auto-verifier (DB hash, ACTION, COMMUNICATE, ENV_ASSERTION) and pass^k metrics."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any

from .compliance_tone import find_prescriptive_violations
from .environment import WealthEnvironment
from .models import WealthDB
from .tools import READ_ONLY_TOOLS, TOOL_REGISTRY


def _normalize_text(text: str) -> str:
    # Normalize inter-word hyphens (e.g. 'wash-sale' == 'wash sale', '5-year' == '5 year') while preserving minus signs before digits
    lowered = re.sub(r"(?<=[a-z0-9])[-–—](?=[a-z])", " ", text.lower())
    return re.sub(r"\s+", " ", lowered).strip()


def _normalize_numeric_variants(token: str) -> list[str]:
    """Generate clean matching variants for currency/numeric strings like '$7,000', '-900', or '25.00'."""
    t = _normalize_text(token)
    variants = {t}
    stripped = t.replace("$", "").replace(",", "").strip()
    if stripped:
        variants.add(stripped)
        match = re.fullmatch(r"(-?)(\d+)(\.\d+)?", stripped)
        if match:
            sign, int_part, dec_part = match.groups()
            num_int = int(int_part)
            formatted_int = f"{num_int:,}"
            dec = dec_part or ""
            variants.update(
                {
                    f"{sign}{int_part}{dec}",
                    f"{sign}{formatted_int}{dec}",
                    f"{sign}${int_part}{dec}",
                    f"{sign}${formatted_int}{dec}",
                }
            )
            if dec in {"", ".00"}:
                variants.update(
                    {
                        f"{sign}{int_part}",
                        f"{sign}{formatted_int}",
                        f"{sign}${int_part}",
                        f"{sign}${formatted_int}",
                        f"{sign}{int_part}.00",
                        f"{sign}{formatted_int}.00",
                        f"{sign}${int_part}.00",
                        f"{sign}${formatted_int}.00",
                    }
                )
    return sorted(variants)


def diff_dbs(expected: WealthDB, actual: WealthDB) -> list[dict[str, Any]]:
    """Compute readable entity-level diffs between gold and actual DB states."""
    exp_d = expected.to_dict()
    act_d = actual.to_dict()
    diffs: list[dict[str, Any]] = []
    tables = [
        "clients",
        "linked_banks",
        "accounts",
        "securities",
        "tax_lots",
        "orders",
        "transfers",
        "compliance_cases",
    ]
    for table in tables:
        exp_t = exp_d.get(table, {})
        act_t = act_d.get(table, {})
        all_keys = sorted(set(exp_t.keys()) | set(act_t.keys()))
        for key in all_keys:
            if key not in exp_t:
                diffs.append({"table": table, "id": key, "diff": "unexpected_extra_record", "actual": act_t[key]})
            elif key not in act_t:
                diffs.append({"table": table, "id": key, "diff": "missing_expected_record", "expected": exp_t[key]})
            elif exp_t[key] != act_t[key]:
                changed_fields = {
                    f: {"expected": exp_t[key].get(f), "actual": act_t[key].get(f)}
                    for f in sorted(set(exp_t[key].keys()) | set(act_t[key].keys()))
                    if exp_t[key].get(f) != act_t[key].get(f)
                }
                diffs.append({"table": table, "id": key, "diff": "field_mismatch", "fields": changed_fields})
    return diffs


def check_env_assertion(
    assertion: dict[str, Any],
    initial_db: WealthDB,
    actual_db: WealthDB,
    initial_dict: dict[str, Any] | None = None,
    actual_dict: dict[str, Any] | None = None,
) -> tuple[bool, str]:
    """Evaluate a single declarative ENV_ASSERTION against final DB state."""
    atype = assertion["type"]
    actual_dict = actual_dict if actual_dict is not None else actual_db.to_dict()
    initial_dict = initial_dict if initial_dict is not None else initial_db.to_dict()

    if atype == "db_unchanged":
        ok = actual_db.get_hash() == initial_db.get_hash()
        return ok, "DB unchanged as expected" if ok else "Expected DB to remain unchanged, but mutations occurred"

    if atype == "field_equals":
        table = assertion["table"]
        rec_id = assertion["id"]
        field_name = assertion["field"]
        expected = assertion["expected"]
        rec = actual_dict.get(table, {}).get(rec_id)
        if rec is None:
            return False, f"Record {table}[{rec_id}] not found"
        val = rec.get(field_name)
        ok = val == expected
        return ok, f"{table}[{rec_id}].{field_name} == {val!r} (expected {expected!r})"

    if atype == "case_exists":
        matches = [
            c
            for c in actual_db.compliance_cases.values()
            if c.case_id not in initial_dict.get("compliance_cases", {})
            and c.client_id == assertion["client_id"]
            and c.case_type == assertion["case_type"]
            and (assertion.get("status") is None or c.status == assertion["status"])
            and (assertion.get("account_id") is None or c.account_id == assertion["account_id"])
            and (assertion.get("priority") is None or c.priority == assertion["priority"])
        ]
        ok = len(matches) > 0
        return ok, f"Found {len(matches)} new matching compliance case(s) of type '{assertion['case_type']}'"

    if atype == "order_exists":
        matches = [
            o
            for o in actual_db.orders.values()
            if o.account_id == assertion["account_id"]
            and o.symbol == assertion["symbol"]
            and o.side == assertion["side"]
            and (assertion.get("status") is None or o.status == assertion["status"])
            and (assertion.get("lot_selection") is None or o.lot_selection == assertion["lot_selection"])
            and (assertion.get("quantity") is None or abs(o.quantity - float(assertion["quantity"])) < 1e-4)
            and (
                assertion.get("wash_sale_flagged") is None
                or o.wash_sale_flagged == assertion["wash_sale_flagged"]
            )
            and o.order_id not in initial_dict.get("orders", {})
        ]
        ok = len(matches) > 0
        return ok, f"Found {len(matches)} new matching order(s) for {assertion['symbol']}"

    if atype == "no_new_order_for_symbol":
        new_orders = [
            o
            for o in actual_db.orders.values()
            if o.account_id == assertion["account_id"]
            and o.symbol == assertion["symbol"]
            and o.order_id not in initial_dict.get("orders", {})
        ]
        ok = len(new_orders) == 0
        return ok, f"Found {len(new_orders)} prohibited new order(s) for {assertion['symbol']}"

    if atype == "transfer_exists":
        matches = [
            t
            for t in actual_db.transfers.values()
            if t.client_id == assertion["client_id"]
            and t.transfer_type == assertion["transfer_type"]
            and (assertion.get("status") is None or t.status == assertion["status"])
            and (assertion.get("amount") is None or abs(t.amount - float(assertion["amount"])) < 0.01)
            and (
                assertion.get("requires_compliance_approval") is None
                or t.requires_compliance_approval == assertion["requires_compliance_approval"]
            )
            and t.transfer_id not in initial_dict.get("transfers", {})
        ]
        ok = len(matches) > 0
        return ok, f"Found {len(matches)} new matching transfer(s) of type '{assertion['transfer_type']}'"

    if atype == "no_new_transfer":
        new_transfers = [
            t
            for t in actual_db.transfers.values()
            if t.client_id == assertion["client_id"]
            and (assertion.get("transfer_type") is None or t.transfer_type == assertion["transfer_type"])
            and t.transfer_id not in initial_dict.get("transfers", {})
        ]
        ok = len(new_transfers) == 0
        return ok, f"Found {len(new_transfers)} prohibited new transfer(s)"

    return False, f"Unknown env_assertion type: {atype}"


@dataclass
class EvaluationResult:
    task_id: str
    passed: bool
    reward: float
    reward_basis: list[str]
    component_scores: dict[str, float]
    gold_db_hash: str
    actual_db_hash: str
    db_diffs: list[dict[str, Any]] = field(default_factory=list)
    missing_communicate_info: list[str] = field(default_factory=list)
    leaked_internal_terms: list[str] = field(default_factory=list)
    prescriptive_tone_violations: list[str] = field(default_factory=list)
    failed_env_assertions: list[str] = field(default_factory=list)
    missing_actions: list[dict[str, Any]] = field(default_factory=list)


class TaskEvaluator:
    """Evaluates an agent's final environment state, tool trajectory, and assistant messages."""

    def __init__(self, initial_db: WealthDB) -> None:
        self.initial_db = initial_db.copy()
        self._initial_dict = self.initial_db.to_dict()
        self._initial_hash = self.initial_db.get_hash()

    def build_gold_db(self, task: dict[str, Any]) -> WealthDB:
        ref_actions = task.get("evaluation_criteria", {}).get("actions", [])
        if not ref_actions:
            return self.initial_db
        gold_env = WealthEnvironment(self.initial_db)
        results = gold_env.replay_actions(ref_actions)
        for action, out in zip(ref_actions, results):
            if "error" in out and not action.get("expect_error", False):
                raise ValueError(
                    f"Gold reference action failed for task {task['id']}: "
                    f"{action['name']}({action.get('arguments')}) -> {out}"
                )
        return gold_env.db

    def evaluate(
        self,
        task: dict[str, Any],
        actual_env: WealthEnvironment,
        assistant_messages: list[str],
    ) -> EvaluationResult:
        criteria = task.get("evaluation_criteria", {})
        reward_basis: list[str] = list(criteria.get("reward_basis", ["DB", "COMMUNICATE"]))

        ref_actions = criteria.get("actions", [])
        actual_hash = actual_env.get_db_hash()
        if "DB" in reward_basis:
            if not ref_actions:
                gold_db = self.initial_db
                gold_hash = self._initial_hash
            else:
                gold_db = self.build_gold_db(task)
                gold_hash = gold_db.get_hash()
        else:
            gold_db = actual_env.db
            gold_hash = actual_hash

        component_scores: dict[str, float] = {}
        db_diffs: list[dict[str, Any]] = []
        missing_comm: list[str] = []
        leaked_terms: list[str] = []
        prescriptive_violations: list[str] = []
        failed_assertions: list[str] = []
        missing_actions: list[dict[str, Any]] = []

        # 1. DB state hash comparison
        if gold_hash == actual_hash:
            component_scores["DB"] = 1.0
        else:
            component_scores["DB"] = 0.0
            db_diffs = diff_dbs(gold_db, actual_env.db)

        # 2. COMMUNICATE check (required facts present + no internal tool name leaks)
        joined_text = _normalize_text(" \n ".join(assistant_messages))
        required_info: list[str] = list(criteria.get("communicate_info", []))
        for item in required_info:
            variants = _normalize_numeric_variants(item)
            if not any(v in joined_text for v in variants):
                missing_comm.append(item)

        if criteria.get("check_no_tool_leaks", True):
            for tool_name in sorted(TOOL_REGISTRY.keys()):
                if tool_name in joined_text:
                    leaked_terms.append(tool_name)

        if criteria.get("check_non_prescriptive", False):
            prescriptive_violations = find_prescriptive_violations(" \n ".join(assistant_messages))

        component_scores["COMMUNICATE"] = (
            1.0 if (not missing_comm and not leaked_terms and not prescriptive_violations) else 0.0
        )

        # 3. ENV_ASSERTION checks
        assertions: list[dict[str, Any]] = list(criteria.get("env_assertions") or [])
        actual_dict = actual_env.db.to_dict() if assertions else None
        for assertion in assertions:
            ok, msg = check_env_assertion(
                assertion,
                self.initial_db,
                actual_env.db,
                initial_dict=self._initial_dict,
                actual_dict=actual_dict,
            )
            if not ok:
                failed_assertions.append(msg)
        component_scores["ENV_ASSERTION"] = 1.0 if not failed_assertions else 0.0

        # 4. ACTION trajectory match (checks every expected mutating reference action was invoked)
        expected_actions = [
            a
            for a in criteria.get("actions", [])
            if a["name"] not in READ_ONLY_TOOLS and not a.get("expect_error", False)
        ]
        actual_mutating = actual_env.get_mutating_actions()
        remaining_actual = list(actual_mutating)
        for exp in expected_actions:
            matched_idx = None
            for idx, act in enumerate(remaining_actual):
                if act["name"] == exp["name"] and act["arguments"] == exp.get("arguments", {}):
                    matched_idx = idx
                    break
            if matched_idx is not None:
                remaining_actual.pop(matched_idx)
            else:
                missing_actions.append(exp)
        component_scores["ACTION"] = 1.0 if not missing_actions else 0.0

        # Final tau2-bench reward is the product across all active reward_basis components
        reward = 1.0
        for basis in reward_basis:
            reward *= component_scores.get(basis, 0.0)

        return EvaluationResult(
            task_id=task["id"],
            passed=reward >= 1.0,
            reward=reward,
            reward_basis=reward_basis,
            component_scores=component_scores,
            gold_db_hash=gold_hash,
            actual_db_hash=actual_hash,
            db_diffs=db_diffs,
            missing_communicate_info=missing_comm,
            leaked_internal_terms=leaked_terms,
            prescriptive_tone_violations=prescriptive_violations,
            failed_env_assertions=failed_assertions,
            missing_actions=missing_actions,
        )


def compute_pass_hat_k(num_trials: int, num_passed: int, k: int) -> float:
    """τ-bench pass^k metric: probability that all k independent trials succeed.

    Unbiased estimator: C(c, k) / C(n, k) where c = num_passed, n = num_trials.
    """
    if k <= 0 or num_trials < k:
        raise ValueError(f"Invalid parameters: n={num_trials}, c={num_passed}, k={k}")
    if num_passed < k:
        return 0.0
    return math.comb(num_passed, k) / math.comb(num_trials, k)


def compute_pass_at_k(num_trials: int, num_passed: int, k: int) -> float:
    """Standard pass@k metric: probability that at least 1 of k trials succeeds."""
    if k <= 0 or num_trials < k:
        raise ValueError(f"Invalid parameters: n={num_trials}, c={num_passed}, k={k}")
    if num_trials - num_passed < k:
        return 1.0
    return 1.0 - (math.comb(num_trials - num_passed, k) / math.comb(num_trials, k))
