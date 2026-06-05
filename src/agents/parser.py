from __future__ import annotations

import re

from agents.base import PromptParse


class ParserAgent:
    COLOR_WORDS = {
        "red",
        "blue",
        "yellow",
        "green",
        "white",
        "black",
        "silver",
        "gold",
        "purple",
        "orange",
        "pink",
        "brown",
    }
    STYLE_KEYWORDS = {
        "watercolor",
        "cinematic",
        "realistic",
        "anime",
        "fantasy",
        "poster",
        "advertisement",
        "editorial",
        "luxury",
        "typography",
        "graphic design",
        "illustration",
        "concept art",
    }

    RELATION_KEYWORDS = {
        "under",
        "beneath",
        "beside",
        "behind",
        "foreground",
        "background",
        "inside",
        "above",
    }
    RELATION_PHRASES = {
        "next to",
        "left of",
        "right of",
        "in front of",
        "in the foreground",
        "in the background",
        "in the center",
        "at the center",
        "on the left",
        "on the right",
        "between",
        "surrounded by",
    }
    ATTRIBUTE_CUES = {
        "wearing",
        "holding",
        "carrying",
        "with",
        "floating",
        "glowing",
        "attached to",
        "decorated with",
    }
    SUBJECT_ENTITY_WORDS = {
        "girl",
        "boy",
        "man",
        "woman",
        "child",
        "person",
        "astronaut",
        "scientist",
        "mage",
        "robot",
        "cat",
        "dog",
        "corgi",
        "fox",
        "bird",
        "dragon",
        "bottle",
        "boat",
    }
    MULTI_SUBJECT_PHRASES = {
        "next to",
        "beside",
        "together",
        "facing each other",
        "standing with",
        "sitting with",
    }
    INTERACTION_VERBS = {
        "reading",
        "playing",
        "holding",
        "carrying",
        "observing",
        "wearing",
        "floating",
        "glowing",
    }
    INTERACTION_OBJECT_WORDS = {
        "book",
        "chess",
        "chessboard",
        "umbrella",
        "glasses",
        "lantern",
        "sphere",
        "kite",
        "backpack",
    }
    CELESTIAL_SCENE_WORDS = {
        "moon",
        "earth",
        "planet",
        "space",
        "lunar",
        "orbit",
    }
    INDOOR_SCENE_WORDS = {
        "cafe",
        "café",
        "coffee shop",
        "restaurant",
        "bedroom",
        "living room",
        "library",
        "office",
        "room",
        "interior",
        "indoors",
    }
    WEATHER_WORDS = {
        "rain",
        "rainy",
        "storm",
        "stormy",
        "snow",
        "snowy",
        "fog",
        "foggy",
    }
    RISK_PRIORITY = [
        "multi_subject_confusion",
        "attribute_binding_error",
        "interaction_object_ambiguity",
        "spatial_relation_ambiguity",
        "celestial_scale_realism_error",
        "indoor_outdoor_boundary_ambiguity",
        "style_content_conflict",
        "detail_under_specification",
    ]

    def parse(self, prompt: str) -> PromptParse:
        normalized = re.sub(r"\s+", " ", prompt.strip())
        lowered = normalized.lower()
        parts = [part.strip() for part in re.split(r"[,;]", normalized) if part.strip()]

        style = [keyword for keyword in self.STYLE_KEYWORDS if keyword in lowered]
        relations = self._extract_relations(lowered)
        interaction_objects = self._extract_interaction_objects(lowered)

        subjects: list[str] = []
        attributes: list[str] = []
        environment: list[str] = []

        if parts:
            subjects.append(parts[0])

        for part in parts[1:]:
            lower_part = part.lower()
            if any(keyword in lower_part for keyword in style):
                style.append(part)
            elif self._contains_relation(lower_part):
                environment.append(part)
            else:
                attributes.append(part)

        risk_labels, risk_details = self._detect_risks(
            lowered=lowered,
            normalized=normalized,
            subjects=subjects,
            attributes=attributes,
            environment=environment,
            style=style,
            relations=relations,
        )
        notes = [
            "Heuristic parser placeholder. Replace with an LLM-backed structured parser later.",
            "Risk labels are currently rule-based and are intended to guide prompt rewriting.",
        ]

        return PromptParse(
            original_prompt=normalized,
            subjects=subjects,
            attributes=attributes,
            environment=environment,
            style=sorted(set(style)),
            relations=sorted(set(relations)),
            interaction_objects=interaction_objects,
            risk_labels=risk_labels,
            risk_details=risk_details,
            notes=notes,
        )

    def _detect_risks(
        self,
        lowered: str,
        normalized: str,
        subjects: list[str],
        attributes: list[str],
        environment: list[str],
        style: list[str],
        relations: list[str],
    ) -> tuple[list[str], list[str]]:
        risks: list[str] = []
        details: list[str] = []
        words = re.findall(r"[a-zA-Z]+", lowered)
        color_hits = [word for word in words if word in self.COLOR_WORDS]
        subject_entity_count = sum(1 for word in words if word in self.SUBJECT_ENTITY_WORDS)

        has_multi_subject = self._looks_multi_subject(lowered, subject_entity_count)
        has_binding_risk = self._looks_attribute_binding_risk(
            lowered=lowered,
            subject_entity_count=subject_entity_count,
            color_count=len(color_hits),
        )
        has_interaction_object_risk = self._looks_interaction_object_risk(lowered)
        has_celestial_scale_risk = self._looks_celestial_scale_risk(lowered)
        has_boundary_risk = self._looks_indoor_outdoor_boundary_risk(lowered)
        if has_multi_subject:
            risks.append("multi_subject_confusion")
            details.append(
                "Multiple entities or coordination cues detected; the model may merge subjects or omit one."
            )

        if has_binding_risk:
            risks.append("attribute_binding_error")
            details.append(
                "Multiple attributes, colors, or attachment cues detected; the model may bind details to the wrong subject."
            )

        if has_interaction_object_risk:
            risks.append("interaction_object_ambiguity")
            details.append(
                "The prompt depends on a defining interaction object; the model may hide it, weaken it, or detach it from the main action."
            )

        if relations:
            risks.append("spatial_relation_ambiguity")
            details.append(
                "Explicit spatial relations detected; the model may distort relative positions."
            )

        if has_celestial_scale_risk:
            risks.append("celestial_scale_realism_error")
            details.append(
                "The prompt includes celestial viewing geometry; the model may exaggerate the size, distance, or placement of planets in the sky."
            )

        if has_boundary_risk:
            risks.append("indoor_outdoor_boundary_ambiguity")
            details.append(
                "Indoor scene words and weather words appear together; the model may place rain, snow, or water effects inside the room."
            )

        if style and (
            len(attributes) + len(environment) >= 2
            or len(normalized.split()) >= 12
            or relations
        ):
            risks.append("style_content_conflict")
            details.append(
                "The prompt mixes strong style terms with substantial scene content; style may overpower semantic fidelity."
            )

        if len(normalized.split()) <= 10 or (
            not attributes and not environment and not relations and len(style) <= 1
        ):
            risks.append("detail_under_specification")
            details.append(
                "The prompt may be too compact for stable generation and could benefit from explicit scene details."
            )

        ordered_risks = [risk for risk in self.RISK_PRIORITY if risk in risks]
        ordered_details = [
            details[risks.index(risk)]
            for risk in ordered_risks
        ]
        return ordered_risks, ordered_details

    def _extract_relations(self, lowered: str) -> list[str]:
        relations = [keyword for keyword in self.RELATION_KEYWORDS if keyword in lowered]
        relations.extend(
            phrase for phrase in self.RELATION_PHRASES if phrase in lowered
        )
        return sorted(set(relations))

    def _contains_relation(self, lowered: str) -> bool:
        return any(keyword in lowered for keyword in self.RELATION_KEYWORDS) or any(
            phrase in lowered for phrase in self.RELATION_PHRASES
        )

    def _looks_multi_subject(self, lowered: str, subject_entity_count: int) -> bool:
        multi_subject_cues = [
            "two ",
            "three ",
            "group of",
            "pair of",
        ]
        if any(cue in lowered for cue in multi_subject_cues):
            return True
        if any(phrase in lowered for phrase in self.MULTI_SUBJECT_PHRASES):
            return True
        return subject_entity_count >= 2

    def _looks_attribute_binding_risk(
        self,
        lowered: str,
        subject_entity_count: int,
        color_count: int,
    ) -> bool:
        if color_count >= 3:
            return True
        if color_count >= 2 and subject_entity_count >= 2:
            return True
        if subject_entity_count >= 2 and any(cue in lowered for cue in {"wearing", "holding", "carrying", "with"}):
            return True
        if subject_entity_count >= 2 and any(cue in lowered for cue in self.ATTRIBUTE_CUES):
            return True
        return False

    def _looks_indoor_outdoor_boundary_risk(self, lowered: str) -> bool:
        has_indoor = any(term in lowered for term in self.INDOOR_SCENE_WORDS)
        has_weather = any(term in lowered for term in self.WEATHER_WORDS)
        return has_indoor and has_weather

    def _looks_celestial_scale_risk(self, lowered: str) -> bool:
        has_moon = "moon" in lowered or "lunar" in lowered
        has_earth = "earth" in lowered
        celestial_count = sum(1 for term in self.CELESTIAL_SCENE_WORDS if term in lowered)
        return (has_moon and has_earth) or celestial_count >= 3

    def _looks_interaction_object_risk(self, lowered: str) -> bool:
        has_action = any(verb in lowered for verb in self.INTERACTION_VERBS)
        has_object = any(obj in lowered for obj in self.INTERACTION_OBJECT_WORDS)
        has_attachment_cue = any(cue in lowered for cue in self.ATTRIBUTE_CUES)
        return has_object and (has_action or has_attachment_cue)

    def _extract_interaction_objects(self, lowered: str) -> list[str]:
        objects = [
            obj for obj in self.INTERACTION_OBJECT_WORDS if obj in lowered
        ]
        return sorted(set(objects))
