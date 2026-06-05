from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class PromptParse:
    original_prompt: str
    subjects: list[str] = field(default_factory=list)
    attributes: list[str] = field(default_factory=list)
    environment: list[str] = field(default_factory=list)
    style: list[str] = field(default_factory=list)
    relations: list[str] = field(default_factory=list)
    interaction_objects: list[str] = field(default_factory=list)
    risk_labels: list[str] = field(default_factory=list)
    risk_details: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PromptVariant:
    name: str
    prompt: str
    rationale: str
    target_risks: list[str] = field(default_factory=list)
    strategy: str = "generic"
    memory_hits: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class GenerationArtifact:
    variant_name: str
    prompt: str
    output_path: str
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class EvaluationResult:
    variant_name: str
    alignment_score: float
    detail_score: float
    composition_score: float
    total_score: float
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class MemoryEntry:
    entry_id: str
    description: str
    guidance: str
    risk_labels: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    interaction_objects: list[str] = field(default_factory=list)
    relations: list[str] = field(default_factory=list)
    priority: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class MemoryRecall:
    entry_id: str
    description: str
    guidance: str
    reason: str
    priority: int = 0
    risk_labels: list[str] = field(default_factory=list)
    interaction_objects: list[str] = field(default_factory=list)
    relations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
