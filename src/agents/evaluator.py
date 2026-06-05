from __future__ import annotations

import re

from agents.base import EvaluationResult, GenerationArtifact, PromptVariant


class EvaluatorAgent:
    def evaluate(
        self,
        original_prompt: str,
        variants: list[PromptVariant],
        artifacts: list[GenerationArtifact],
    ) -> list[EvaluationResult]:
        original_terms = self._tokenize(original_prompt)
        artifact_map = {artifact.variant_name: artifact for artifact in artifacts}
        results: list[EvaluationResult] = []

        for variant in variants:
            variant_terms = self._tokenize(variant.prompt)
            overlap = len(original_terms & variant_terms)
            alignment_score = min(5.0, 2.0 + overlap / max(1, len(original_terms)) * 3.0)
            detail_score = min(5.0, 1.5 + len(variant.prompt.split()) / 8.0)
            composition_bonus = 1.0 if "composition" in variant.prompt.lower() else 0.0
            composition_score = min(5.0, 2.0 + composition_bonus + ("lighting" in variant.prompt.lower()))
            total_score = round(alignment_score + detail_score + composition_score, 2)

            notes = [
                "Mock evaluator score.",
                f"Artifact saved at: {artifact_map[variant.name].output_path}",
            ]
            results.append(
                EvaluationResult(
                    variant_name=variant.name,
                    alignment_score=round(alignment_score, 2),
                    detail_score=round(detail_score, 2),
                    composition_score=round(float(composition_score), 2),
                    total_score=total_score,
                    notes=notes,
                )
            )

        return sorted(results, key=lambda item: item.total_score, reverse=True)

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        return set(re.findall(r"[a-zA-Z]{3,}", text.lower()))
