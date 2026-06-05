from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from agents.evaluator import EvaluatorAgent
from agents.generator import GeneratorAgent
from agents.memory import MemoryAgent
from agents.parser import ParserAgent
from agents.rewriter import RewriterAgent
from config import RuntimeConfig


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the PJ3 multi-agent prompt optimization pipeline."
    )
    parser.add_argument("--prompt", type=str, help="Run a single prompt.")
    parser.add_argument(
        "--prompt-file",
        type=str,
        help="Path to a JSON file containing prompt records.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit the number of prompt records loaded from --prompt-file.",
    )
    parser.add_argument(
        "--run-name",
        type=str,
        default=None,
        help="Optional custom name for the results folder.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Skip image generation and only save parse/rewrite artifacts.",
    )
    parser.add_argument(
        "--max-variants",
        type=int,
        default=None,
        help="Limit the number of prompt variants used per prompt.",
    )
    parser.add_argument(
        "--image-provider",
        choices=("ark", "openrouter"),
        default=None,
        help="Image generation provider. Defaults to PJ3_IMAGE_PROVIDER or ark.",
    )
    parser.add_argument(
        "--image-model",
        type=str,
        default=None,
        help="Override the image model for the selected provider.",
    )
    parser.add_argument(
        "--image-size",
        type=str,
        default=None,
        help="Override output image size, for example 2048x2048.",
    )
    parser.add_argument(
        "--allow-mock-generation",
        action="store_true",
        help="Allow explicit mock outputs when the provider is unavailable. Do not use for final experiments.",
    )
    parser.add_argument(
        "--check-provider",
        action="store_true",
        help="Check the selected image provider configuration and API key presence, then exit.",
    )
    parser.add_argument(
        "--check-openrouter",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    return parser.parse_args()


def slugify(text: str, max_length: int = 48) -> str:
    lowered = text.lower()
    lowered = re.sub(r"[^a-z0-9]+", "_", lowered)
    lowered = lowered.strip("_")
    if not lowered:
        return "prompt"
    return lowered[:max_length].rstrip("_")


def load_prompt_records(args: argparse.Namespace, config: RuntimeConfig) -> list[dict[str, Any]]:
    if args.prompt:
        return [{"id": "manual", "category": "manual", "prompt": args.prompt}]

    prompt_file = Path(args.prompt_file) if args.prompt_file else config.data_dir / "prompts.json"
    records = json.loads(prompt_file.read_text(encoding="utf-8"))
    if args.limit is not None:
        records = records[: args.limit]
    return records


def save_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def save_manual_review_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "prompt_id",
        "category",
        "variant_name",
        "prompt",
        "output_path",
        "alignment_score",
        "detail_score",
        "composition_score",
        "overall_score",
        "human_preference",
        "comments",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def check_provider(config: RuntimeConfig) -> None:
    generator_agent = GeneratorAgent(config)
    print(json.dumps(generator_agent.check_provider(), indent=2, ensure_ascii=False))


def apply_cli_overrides(config: RuntimeConfig, args: argparse.Namespace) -> RuntimeConfig:
    updates: dict[str, Any] = {}
    provider = args.image_provider or config.image_provider

    if args.allow_mock_generation:
        updates["allow_mock_generation"] = True
    if args.image_provider:
        updates["image_provider"] = args.image_provider
    if args.image_size:
        updates["image_size"] = args.image_size
        updates["openrouter_image_size"] = args.image_size
    if args.image_model:
        if provider == "openrouter":
            updates["openrouter_image_model"] = args.image_model
        else:
            updates["ark_image_model"] = args.image_model

    return replace(config, **updates) if updates else config


def main() -> None:
    args = parse_args()
    config = apply_cli_overrides(RuntimeConfig(), args)

    if args.check_provider or args.check_openrouter:
        check_provider(config)
        return

    records = load_prompt_records(args, config)

    run_name = args.run_name or datetime.now().strftime("run_%Y%m%d_%H%M%S")
    run_dir = config.results_dir / run_name
    run_dir.mkdir(parents=True, exist_ok=True)

    parser_agent = ParserAgent()
    memory_agent = MemoryAgent(config.memory_store_path)
    rewriter_agent = RewriterAgent()
    generator_agent = GeneratorAgent(config)
    evaluator_agent = EvaluatorAgent()

    summary: list[dict[str, Any]] = []
    manual_review_rows: list[dict[str, Any]] = []

    for index, record in enumerate(records, start=1):
        prompt = record["prompt"]
        prompt_id = record.get("id", f"prompt_{index:02d}")
        prompt_dir = run_dir / f"{index:02d}_{prompt_id}_{slugify(prompt)}"
        prompt_dir.mkdir(parents=True, exist_ok=True)

        parsed = parser_agent.parse(prompt)
        memory_recalls = memory_agent.recall(parsed)
        variants = rewriter_agent.rewrite(parsed, memory_recalls)
        if args.max_variants is not None:
            variants = variants[: max(1, args.max_variants)]

        if args.dry_run:
            artifacts: list[dict[str, Any]] = []
            evaluations: list[dict[str, Any]] = []
            best_variant_name = None
            best_total_score = None
        else:
            generation_artifacts = generator_agent.generate(variants, prompt_dir / "generated")
            evaluation_results = evaluator_agent.evaluate(prompt, variants, generation_artifacts)
            best_result = evaluation_results[0]
            artifacts = [artifact.to_dict() for artifact in generation_artifacts]
            evaluations = [item.to_dict() for item in evaluation_results]
            best_variant_name = best_result.variant_name
            best_total_score = best_result.total_score

        save_json(prompt_dir / "parse.json", parsed.to_dict())
        save_json(
            prompt_dir / "memory_recalls.json",
            [recall.to_dict() for recall in memory_recalls],
        )
        save_json(prompt_dir / "variants.json", [variant.to_dict() for variant in variants])
        save_json(prompt_dir / "artifacts.json", artifacts)
        save_json(prompt_dir / "evaluations.json", evaluations)

        evaluation_map = {item["variant_name"]: item for item in evaluations}
        artifact_map = {item["variant_name"]: item for item in artifacts}
        for variant in variants:
            evaluation = evaluation_map.get(variant.name, {})
            artifact = artifact_map.get(variant.name, {})
            manual_review_rows.append(
                {
                    "prompt_id": prompt_id,
                    "category": record.get("category", "unknown"),
                    "variant_name": variant.name,
                    "prompt": variant.prompt,
                    "output_path": artifact.get("output_path", ""),
                    "alignment_score": evaluation.get("alignment_score", ""),
                    "detail_score": evaluation.get("detail_score", ""),
                    "composition_score": evaluation.get("composition_score", ""),
                    "overall_score": evaluation.get("total_score", ""),
                    "human_preference": "",
                    "comments": "",
                }
            )

        summary.append(
            {
                "id": prompt_id,
                "category": record.get("category", "unknown"),
                "prompt": prompt,
                "dry_run": args.dry_run,
                "image_provider": config.image_provider,
                "image_model": (
                    config.openrouter_image_model
                    if config.image_provider == "openrouter"
                    else config.ark_image_model
                ),
                "image_size": config.image_size,
                "variant_count": len(variants),
                "memory_hit_count": len(memory_recalls),
                "memory_hits": [recall.entry_id for recall in memory_recalls],
                "estimated_image_calls": 0 if args.dry_run else len(variants),
                "best_variant": best_variant_name,
                "best_total_score": best_total_score,
                "result_dir": str(prompt_dir),
            }
        )

    save_json(run_dir / "summary.json", summary)
    save_manual_review_csv(run_dir / "manual_review.csv", manual_review_rows)
    print(f"Saved run artifacts to: {run_dir}")


if __name__ == "__main__":
    main()
