#!/usr/bin/env python3
"""Plug-and-play live LLM benchmark runner & HTML/Markdown leaderboard generator for tau-wealth.

Examples:
  # 1) Offline 3-model demo report across all 180 unique scenarios (all 11 pillars):
  python3 scripts/run_model_eval.py --dataset-dir data/frontier_finance_10000 --mock-demo --output-dir reports

  # 2) Live evaluation against any OpenAI-compatible API (OpenAI, Gemini, Anthropic gateway, vLLM, Ollama):
  OPENAI_API_KEY=sk-... python3 scripts/run_model_eval.py \
      --dataset-dir data/frontier_finance_10000 \
      --base-url https://api.openai.com/v1 \
      --model gpt-4.1 \
      --split red_team --limit 50 --trials 3 \
      --output-dir reports/gpt41_redteam
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tau_wealth.eval_runner import (  # noqa: E402
    render_leaderboard_html,
    render_leaderboard_markdown,
    run_live_eval,
    run_mock_demo_eval,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run live OpenAI-compatible LLMs or a 3-model demo against tau-wealth and generate HTML/Markdown leaderboards."
    )
    parser.add_argument("--dataset-dir", default="data/frontier_finance_10000", help="Path to generated dataset directory")
    parser.add_argument("--output-dir", default="reports", help="Directory to write predictions & HTML/MD/JSON reports")
    parser.add_argument("--mock-demo", action="store_true", help="Run offline 3-model demo through real TaskEvaluator & generate sample reports")
    parser.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"), help="OpenAI-compatible API base URL")
    parser.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY", ""), help="API key (defaults to $OPENAI_API_KEY)")
    parser.add_argument("--model", default="", help="Model name to evaluate (required unless --mock-demo)")
    parser.add_argument("--model-label", default=None, help="Optional display label for leaderboard")
    parser.add_argument(
        "--split",
        default="test",
        help="Task split from split_tasks.json: all | test | val | train | boss_fights | red_team | quant_math | expat_global",
    )
    parser.add_argument("--limit", type=int, default=180, help="Maximum tasks to evaluate (0 = all in split)")
    parser.add_argument("--trials", type=int, default=3, help="Repeated trials per task to compute pass^k consistency")
    parser.add_argument("--temperature", type=float, default=0.0, help="Sampling temperature (use >0 for multi-trial pass^k)")
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    limit = None if args.limit <= 0 else args.limit

    if args.mock_demo:
        report = run_mock_demo_eval(
            dataset_dir=args.dataset_dir,
            output_dir=out_dir,
            limit=limit or 180,
            trials=args.trials,
        )
        print(json.dumps({"leaderboard": report["leaderboard"], "artifact_paths": report["artifact_paths"]}, indent=2))
        return 0

    if not args.model:
        parser.error("--model is required for live API evaluation (or pass --mock-demo for offline demo).")
    if not args.api_key:
        parser.error("--api-key or $OPENAI_API_KEY is required for live API evaluation.")

    safe_name = (args.model_label or args.model).replace("/", "_").replace(":", "_")
    pred_out = out_dir / f"predictions_{safe_name}.jsonl"
    report = run_live_eval(
        dataset_dir=args.dataset_dir,
        base_url=args.base_url,
        api_key=args.api_key,
        model=args.model,
        model_label=args.model_label,
        split=args.split,
        limit=limit,
        trials=args.trials,
        temperature=args.temperature,
        predictions_out=pred_out,
    )
    (out_dir / f"leaderboard_{safe_name}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out_dir / f"leaderboard_{safe_name}.md").write_text(render_leaderboard_markdown(report), encoding="utf-8")
    (out_dir / f"leaderboard_{safe_name}.html").write_text(render_leaderboard_html(report), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
