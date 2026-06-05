from __future__ import annotations

import json
from pathlib import Path

from agents.base import MemoryEntry, MemoryRecall, PromptParse


class MemoryAgent:
    def __init__(self, memory_path: Path) -> None:
        self.memory_path = memory_path
        self.entries = self._load_entries(memory_path)

    def recall(self, parsed: PromptParse) -> list[MemoryRecall]:
        prompt_lower = parsed.original_prompt.lower()
        recalls: list[tuple[int, MemoryRecall]] = []

        for entry in self.entries:
            matched_reasons: list[str] = []

            if entry.risk_labels:
                if not all(risk in parsed.risk_labels for risk in entry.risk_labels):
                    continue
                matched_reasons.append(
                    f"risk labels matched: {', '.join(entry.risk_labels)}"
                )

            if entry.keywords:
                if not all(keyword.lower() in prompt_lower for keyword in entry.keywords):
                    continue
                matched_reasons.append(
                    f"keywords matched: {', '.join(entry.keywords)}"
                )

            if entry.interaction_objects:
                if not all(
                    obj in parsed.interaction_objects for obj in entry.interaction_objects
                ):
                    continue
                matched_reasons.append(
                    "interaction objects matched: "
                    + ", ".join(entry.interaction_objects)
                )

            if entry.relations:
                if not all(relation in parsed.relations for relation in entry.relations):
                    continue
                matched_reasons.append(
                    f"relations matched: {', '.join(entry.relations)}"
                )

            recall = MemoryRecall(
                entry_id=entry.entry_id,
                description=entry.description,
                guidance=entry.guidance,
                reason="; ".join(matched_reasons) if matched_reasons else "generic match",
                priority=entry.priority,
                risk_labels=list(entry.risk_labels),
                interaction_objects=list(entry.interaction_objects),
                relations=list(entry.relations),
            )
            match_score = (
                len(entry.risk_labels)
                + len(entry.keywords)
                + len(entry.interaction_objects)
                + len(entry.relations)
            )
            recalls.append((match_score, recall))

        recalls.sort(key=lambda item: (item[1].priority, item[0]), reverse=True)
        return [recall for _, recall in recalls]

    @staticmethod
    def _load_entries(memory_path: Path) -> list[MemoryEntry]:
        if not memory_path.exists():
            return []

        raw_entries = json.loads(memory_path.read_text(encoding="utf-8"))
        entries: list[MemoryEntry] = []
        for item in raw_entries:
            entries.append(
                MemoryEntry(
                    entry_id=item["entry_id"],
                    description=item["description"],
                    guidance=item["guidance"],
                    risk_labels=item.get("risk_labels", []),
                    keywords=item.get("keywords", []),
                    interaction_objects=item.get("interaction_objects", []),
                    relations=item.get("relations", []),
                    priority=int(item.get("priority", 0)),
                )
            )
        return entries
