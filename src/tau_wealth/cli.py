"""CLI entry points for generating, verifying, scoring, and reporting on synthetic tau-wealth datasets."""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
from typing import Any, Sequence

from .environment import WealthEnvironment
from .eval_runner import render_leaderboard_html, render_leaderboard_markdown
from .evaluator import TaskEvaluator
from .generator import generate_dataset, generate_sharded_corpus
from .models import WealthDB
from .rubric_scorer import score_predictions


def cmd_generate(args: argparse.Namespace) -> int:
    manifest = generate_dataset(
        output_dir=args.output_dir,
        num_clients=args.num_clients,
        num_tasks=args.num_tasks,
        seed=args.seed,
        reference_date=args.reference_date,
        suite=args.suite,
    )
    print(json.dumps(manifest, indent=2))
    return 0


def cmd_generate_corpus(args: argparse.Namespace) -> int:
    manifest = generate_sharded_corpus(
        output_dir=args.output_dir,
        num_conversations=args.num_conversations,
        shard_size=args.shard_size,
        seed=args.seed,
        reference_date=args.reference_date,
        suite=args.suite,
        workers=args.workers,
    )
    summary = {k: v for k, v in manifest.items() if k != "shards"}
    print(json.dumps(summary, indent=2))
    return 0


def cmd_score_predictions(args: argparse.Namespace) -> int:
    report = score_predictions(
        dataset_dir=args.dataset_dir,
        predictions_path=args.predictions_jsonl,
        text_only=args.text_only,
    )
    print(json.dumps(report, indent=2))
    return 0


def cmd_render_report(args: argparse.Namespace) -> int:
    report = score_predictions(
        dataset_dir=args.dataset_dir,
        predictions_path=args.predictions_jsonl,
        text_only=args.text_only,
    )
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.prefix}.json"
    md_path = out_dir / f"{args.prefix}.md"
    html_path = out_dir / f"{args.prefix}.html"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md_path.write_text(render_leaderboard_markdown(report), encoding="utf-8")
    html_path.write_text(render_leaderboard_html(report), encoding="utf-8")
    print(
        json.dumps(
            {
                "json": str(json_path),
                "markdown": str(md_path),
                "html": str(html_path),
                "models_ranked": len(report.get("leaderboard", [])),
            },
            indent=2,
        )
    )
    return 0


def _verify_shard_batch(job: tuple[str, str, list[tuple[dict[str, Any], dict[str, Any]]]]) -> tuple[int, int, list[str]]:
    """Top-level picklable worker that verifies all conversations belonging to a single DB shard."""
    dataset_dir_str, db_rel_path, items = job
    db_path = Path(dataset_dir_str) / db_rel_path
    db = WealthDB.from_dict(json.loads(db_path.read_text(encoding="utf-8")))
    evaluator = TaskEvaluator(db)

    passed = 0
    failures: list[str] = []
    for task, conv in items:
        env = WealthEnvironment(db)
        assistant_msgs: list[str] = []
        for msg in conv["messages"]:
            if msg["role"] == "assistant":
                if msg.get("content"):
                    assistant_msgs.append(msg["content"])
                for tc in msg.get("tool_calls") or []:
                    fn = tc["function"]
                    env.execute_tool(fn["name"], json.loads(fn["arguments"]))
        res = evaluator.evaluate(task, env, assistant_msgs)
        if res.passed:
            passed += 1
        else:
            failures.append(
                f"FAIL {task['id']}: scores={res.component_scores} "
                f"missing_comm={res.missing_communicate_info} "
                f"prescriptive={res.prescriptive_tone_violations} "
                f"failed_assertions={res.failed_env_assertions}"
            )
    return passed, len(items), failures


def cmd_verify(args: argparse.Namespace) -> int:
    dataset_dir = Path(args.dataset_dir)
    tasks = json.loads((dataset_dir / "tasks.json").read_text(encoding="utf-8"))
    tasks_by_id = {t["id"]: t for t in tasks}

    is_sharded = not (dataset_dir / "db.json").exists() and (dataset_dir / "shards").exists()
    grouped: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    with (dataset_dir / "conversations.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            conv = json.loads(line)
            task = tasks_by_id[conv["task_id"]]
            key = conv["db_path"] if is_sharded else "db.json"
            grouped[key].append((task, conv))

    jobs = [(str(dataset_dir), db_rel, items) for db_rel, items in sorted(grouped.items())]
    effective_workers = max(1, min(getattr(args, "workers", 1), len(jobs), os.cpu_count() or 1))

    passed = 0
    total = 0
    all_failures: list[str] = []
    if effective_workers > 1 and len(jobs) > 1:
        with ProcessPoolExecutor(max_workers=effective_workers) as pool:
            for p, t, fails in pool.map(_verify_shard_batch, jobs):
                passed += p
                total += t
                all_failures.extend(fails)
    else:
        for job in jobs:
            p, t, fails = _verify_shard_batch(job)
            passed += p
            total += t
            all_failures.extend(fails)

    for line in all_failures[:25]:
        print(line)
    print(f"Verified {passed}/{total} gold conversations (pass rate: {passed / max(total, 1):.1%}).")
    return 0 if passed == total else 1


def build_parser() -> argparse.ArgumentParser:
    default_workers = min(16, os.cpu_count() or 4)
    parser = argparse.ArgumentParser(
        prog="tau-wealth",
        description="Generate, verify, score, and render leaderboards for synthetic wealth management τ-bench datasets.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate a new synthetic dataset bundle.")
    gen.add_argument("--output-dir", default="data/wealth_starter", help="Output directory")
    gen.add_argument("--num-clients", type=int, default=30, help="Number of synthetic clients")
    gen.add_argument("--num-tasks", type=int, default=25, help="Number of evaluation tasks")
    gen.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed")
    gen.add_argument("--reference-date", default="2026-12-11", help="Simulated 'today' date (YYYY-MM-DD)")
    gen.add_argument(
        "--suite",
        choices=["wealth_ops", "tax_catches", "last_exam"],
        default="wealth_ops",
        help="Scenario suite: 'wealth_ops', 'tax_catches' (17 IRS catches), or 'last_exam' (163 extreme traps)",
    )
    gen.set_defaults(func=cmd_generate)

    corpus = sub.add_parser(
        "generate-corpus",
        help="Generate a high-scale sharded multi-thousand conversation corpus (e.g., 10,000 verified chats).",
    )
    corpus.add_argument("--output-dir", default="data/frontier_finance_10000", help="Output directory")
    corpus.add_argument("--num-conversations", type=int, default=10000, help="Total verified conversations to generate")
    corpus.add_argument("--shard-size", type=int, default=50, help="Clients/conversations per isolated DB shard")
    corpus.add_argument("--seed", type=int, default=2028, help="Deterministic RNG seed")
    corpus.add_argument("--reference-date", default="2026-12-11", help="Simulated 'today' date (YYYY-MM-DD)")
    corpus.add_argument("--workers", type=int, default=default_workers, help="Parallel worker processes across shards")
    corpus.add_argument(
        "--suite",
        choices=["mega", "last_exam", "tax_catches"],
        default="mega",
        help="'mega' mixes all 163 Last Exam + 17 IRS Tax Catches (180 scenarios total)",
    )
    corpus.set_defaults(func=cmd_generate_corpus)

    ver = sub.add_parser("verify", help="Replay and auto-grade conversations.jsonl against db.json and tasks.json.")
    ver.add_argument("dataset_dir", nargs="?", default="data/wealth_starter", help="Dataset directory to verify")
    ver.add_argument("--workers", type=int, default=default_workers, help="Parallel worker processes for sharded verification")
    ver.set_defaults(func=cmd_verify)

    sc = sub.add_parser(
        "score-predictions",
        help="Score one or more candidate LLMs' predictions JSONL and output a pillar-by-pillar leaderboard.",
    )
    sc.add_argument("dataset_dir", help="Dataset directory (single-DB or sharded corpus)")
    sc.add_argument("predictions_jsonl", help="Path to model predictions JSONL")
    sc.add_argument("--text-only", action="store_true", help="Grade rubric elements + FINRA tone without tool execution")
    sc.set_defaults(func=cmd_score_predictions)

    rr = sub.add_parser(
        "render-report",
        help="Score predictions JSONL and render institutional HTML, Markdown, and JSON head-to-head leaderboard reports.",
    )
    rr.add_argument("dataset_dir", help="Dataset directory (single-DB or sharded corpus)")
    rr.add_argument("predictions_jsonl", help="Path to model predictions JSONL")
    rr.add_argument("--output-dir", default="reports", help="Output directory for HTML/MD/JSON reports")
    rr.add_argument("--prefix", default="leaderboard_report", help="Filename prefix for rendered reports")
    rr.add_argument("--text-only", action="store_true", help="Grade rubric elements + FINRA tone without tool execution")
    rr.set_defaults(func=cmd_render_report)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
