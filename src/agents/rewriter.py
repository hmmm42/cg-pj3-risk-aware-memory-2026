from __future__ import annotations

import re

from agents.base import MemoryRecall, PromptParse, PromptVariant


class RewriterAgent:
    HIGH_SALIENCE_OBJECTS = {"chess", "chessboard"}

    OBJECT_GUIDANCE = {
        "book": (
            "Show the book clearly in the subject's hands with readable pages or a visible cover. "
            "The reading action should be unmistakable."
        ),
        "chess": (
            "Render a realistic chessboard between the players with recognizable chess pieces arranged on clear alternating squares. "
            "Do not replace the board with an abstract glowing interface."
        ),
        "chessboard": (
            "Render a realistic chessboard between the players with recognizable chess pieces arranged on clear alternating squares. "
            "Do not replace the board with an abstract glowing interface."
        ),
        "umbrella": (
            "Keep the umbrella large, readable, and clearly held by the correct subject. "
            "The umbrella should visually function as rain protection, not as a background prop."
        ),
        "glasses": (
            "Keep the glasses clearly visible on the correct subject's face and do not drop or relocate them."
        ),
        "lantern": (
            "Keep the lantern clearly visible, emitting light, and spatially attached to the correct subject."
        ),
        "sphere": (
            "Keep the sphere clearly visible and structurally believable, with the observed content inside it rather than floating separately."
        ),
        "kite": (
            "Keep the kite clearly visible and attached to the correct subject with a believable line or handle."
        ),
        "backpack": (
            "Keep the backpack clearly visible on the correct subject's back or shoulder and do not swap it to another subject."
        ),
    }

    RISK_GUIDANCE = {
        "multi_subject_confusion": (
            "Keep all subjects visible, distinct, and clearly separated."
        ),
        "attribute_binding_error": (
            "Bind each color, accessory, and action to the correct subject without swapping props or clothing."
        ),
        "interaction_object_ambiguity": (
            "Keep the action-defining object clearly visible and attached to the correct subject."
        ),
        "spatial_relation_ambiguity": (
            "Preserve the intended spatial layout, especially side-by-side, front/back, and inside/outside relations."
        ),
        "celestial_scale_realism_error": (
            "Keep celestial scale physically plausible; for Moon scenes, Earth should appear distant and not dominate the sky."
        ),
        "indoor_outdoor_boundary_ambiguity": (
            "Keep weather outside indoor spaces unless the prompt explicitly asks for indoor rain or water."
        ),
        "style_content_conflict": (
            "Preserve the requested style without sacrificing subject identity or scene fidelity."
        ),
        "detail_under_specification": (
            "Add a few concrete details while keeping the original scene intact."
        ),
    }

    def rewrite(
        self,
        parsed: PromptParse,
        recalls: list[MemoryRecall] | None = None,
    ) -> list[PromptVariant]:
        base = parsed.original_prompt
        active_risks = parsed.risk_labels or ["detail_under_specification"]
        memory_recalls = recalls or []
        risk_guidance = self._build_risk_guidance(active_risks, parsed.interaction_objects)
        object_guidance = self._build_object_guidance(parsed.interaction_objects, memory_recalls)
        memory_guidance = self._build_memory_guidance(memory_recalls)
        memory_hits = [recall.entry_id for recall in memory_recalls]
        risk_summary = ", ".join(active_risks)
        appended_constraints = self._build_constraint_suffix(
            risk_guidance=risk_guidance,
            object_guidance=object_guidance,
            memory_guidance=memory_guidance,
        )

        variants = [
            PromptVariant(
                name="baseline_clean",
                prompt=base,
                rationale="Keep the original prompt as the direct baseline.",
                target_risks=[],
                strategy="baseline",
            ),
            PromptVariant(
                name="risk_aware_primary",
                prompt=f"{base} {appended_constraints}",
                rationale=(
                    "Apply risk-aware prompt restructuring to reduce likely failure modes: "
                    f"{risk_summary}."
                ),
                target_risks=active_risks,
                strategy="risk_aware_primary",
                memory_hits=memory_hits,
            ),
            PromptVariant(
                name="risk_aware_composition",
                prompt=(
                    f"{base} {appended_constraints} "
                    "Use strong composition, a clear focal point, readable subject separation, balanced layout, and uncluttered negative space."
                ),
                rationale=(
                    "Combine risk-aware rewriting with composition control so the improved prompt is easier to evaluate visually."
                ),
                target_risks=active_risks,
                strategy="risk_aware_composition",
                memory_hits=memory_hits,
            ),
            PromptVariant(
                name="risk_aware_precision",
                prompt=(
                    f"{base} {appended_constraints} "
                    "Use accurate object relationships, polished lighting, rich local detail, consistent materials, and clean edge definition."
                ),
                rationale=(
                    "Prioritize precise attribute binding and detail fidelity while keeping the same risk-aware constraints."
                ),
                target_risks=active_risks,
                strategy="risk_aware_precision",
                memory_hits=memory_hits,
            ),
        ]
        return variants

    def _build_risk_guidance(
        self,
        active_risks: list[str],
        interaction_objects: list[str],
    ) -> str:
        filtered_risks = [risk for risk in active_risks if risk != "detail_under_specification"]
        if not filtered_risks:
            filtered_risks = list(active_risks)

        if interaction_objects and "interaction_object_ambiguity" in filtered_risks:
            filtered_risks = [
                risk for risk in filtered_risks if risk != "interaction_object_ambiguity"
            ]

        if len(filtered_risks) >= 3 and "style_content_conflict" in filtered_risks:
            filtered_risks = [
                risk for risk in filtered_risks if risk != "style_content_conflict"
            ]

        guidance_parts = [
            self.RISK_GUIDANCE[risk]
            for risk in filtered_risks[:3]
            if risk in self.RISK_GUIDANCE
        ]
        return " ".join(guidance_parts)

    def _build_object_guidance(
        self,
        interaction_objects: list[str],
        recalls: list[MemoryRecall],
    ) -> str:
        covered_objects = {
            obj
            for recall in recalls
            for obj in recall.interaction_objects
        }
        guidance_parts = [
            self.OBJECT_GUIDANCE[obj]
            for obj in interaction_objects
            if obj in self.OBJECT_GUIDANCE
            and (obj not in covered_objects or obj in self.HIGH_SALIENCE_OBJECTS)
        ]
        if not guidance_parts:
            return ""
        return " ".join(guidance_parts[:2])

    @staticmethod
    def _build_memory_guidance(recalls: list[MemoryRecall]) -> str:
        if not recalls:
            return ""
        return " ".join(recall.guidance for recall in recalls[:2])

    @staticmethod
    def _normalize_sentence(text: str) -> str:
        cleaned = re.sub(r"\s+", " ", text.strip())
        return cleaned.rstrip(". ")

    def _build_constraint_suffix(
        self,
        risk_guidance: str,
        object_guidance: str,
        memory_guidance: str,
    ) -> str:
        sections = [
            self._normalize_sentence(risk_guidance),
            self._normalize_sentence(object_guidance),
        ]
        normalized_memory = self._normalize_sentence(memory_guidance)
        if normalized_memory:
            sections.append(normalized_memory)

        deduped_sections: list[str] = []
        seen: set[str] = set()
        for section in sections:
            if not section:
                continue
            key = section.lower()
            if key in seen:
                continue
            seen.add(key)
            deduped_sections.append(section)

        if not deduped_sections:
            return ""

        return "Constraints: " + " ".join(f"{section}." for section in deduped_sections)
