from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RESULTS_DIR = ROOT_DIR / "results"
MEMORY_STORE_PATH = DATA_DIR / "strategy_memory.json"


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _first_env(*names: str) -> str:
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return ""


@dataclass(frozen=True)
class RuntimeConfig:
    root_dir: Path = ROOT_DIR
    data_dir: Path = DATA_DIR
    results_dir: Path = RESULTS_DIR
    memory_store_path: Path = MEMORY_STORE_PATH
    image_provider: str = field(
        default_factory=lambda: os.getenv("PJ3_IMAGE_PROVIDER", "ark").strip()
    )
    image_size: str = field(
        default_factory=lambda: os.getenv("PJ3_IMAGE_SIZE", "2048x2048").strip()
    )
    image_output_format: str = field(
        default_factory=lambda: os.getenv("PJ3_IMAGE_OUTPUT_FORMAT", "png").strip()
    )
    ark_api_key: str = field(
        default_factory=lambda: _first_env("ARK_API_KEY", "VOLCENGINE_ARK_API_KEY")
    )
    ark_base_url: str = field(
        default_factory=lambda: os.getenv(
            "ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3"
        ).strip()
    )
    ark_image_model: str = field(
        default_factory=lambda: os.getenv(
            "ARK_IMAGE_MODEL", "doubao-seedream-5-0-260128"
        ).strip()
    )
    ark_watermark: bool = field(
        default_factory=lambda: _env_bool("ARK_IMAGE_WATERMARK", False)
    )
    openrouter_api_key: str = field(
        default_factory=lambda: os.getenv("OPENROUTER_API_KEY", "").strip()
    )
    openrouter_base_url: str = field(
        default_factory=lambda: os.getenv(
            "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1/chat/completions"
        ).strip()
    )
    openrouter_key_url: str = field(
        default_factory=lambda: os.getenv(
            "OPENROUTER_KEY_URL", "https://openrouter.ai/api/v1/key"
        ).strip()
    )
    openrouter_image_model: str = field(
        default_factory=lambda: os.getenv(
            "OPENROUTER_IMAGE_MODEL", "google/gemini-2.5-flash-image"
        ).strip()
    )
    openrouter_modalities: tuple[str, ...] = field(
        default_factory=lambda: tuple(
            item.strip()
            for item in os.getenv("OPENROUTER_MODALITIES", "image,text").split(",")
            if item.strip()
        )
    )
    openrouter_aspect_ratio: str = field(
        default_factory=lambda: os.getenv("OPENROUTER_IMAGE_ASPECT_RATIO", "1:1").strip()
    )
    openrouter_image_size: str = field(
        default_factory=lambda: os.getenv("OPENROUTER_IMAGE_SIZE", "1K").strip()
    )
    openrouter_timeout_seconds: int = field(
        default_factory=lambda: int(os.getenv("OPENROUTER_TIMEOUT_SECONDS", "120"))
    )
    allow_mock_generation: bool = field(
        default_factory=lambda: _env_bool("PJ3_ALLOW_MOCK_GENERATION", False)
    )
