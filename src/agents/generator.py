from __future__ import annotations

import base64
import binascii
import json
import mimetypes
from pathlib import Path
from urllib import error, request
from urllib.parse import unquote, urlparse

from agents.base import GenerationArtifact, PromptVariant
from config import RuntimeConfig


class GeneratorAgent:
    def __init__(self, config: RuntimeConfig | None = None) -> None:
        self.config = config or RuntimeConfig()

    def generate(self, variants: list[PromptVariant], output_dir: Path) -> list[GenerationArtifact]:
        provider = self._normalize_provider(self.config.image_provider)
        api_key = self._provider_api_key(provider)
        if not api_key:
            if not self.config.allow_mock_generation:
                raise RuntimeError(
                    f"{self._provider_key_name(provider)} is not set. Use --dry-run for prompt preparation "
                    "or --allow-mock-generation for an explicit offline smoke test."
                )
            return self._generate_mock(
                variants,
                output_dir,
                reason=f"{self._provider_key_name(provider)} is not set. Mock generation was explicitly enabled.",
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        artifacts: list[GenerationArtifact] = []

        for index, variant in enumerate(variants, start=1):
            try:
                artifact = self._generate_with_provider(provider, variant, output_dir, index)
            except Exception as exc:
                if not self.config.allow_mock_generation:
                    raise RuntimeError(
                        f"{provider} generation failed for variant {variant.name}: {exc}"
                    ) from exc
                artifact = self._generate_single_mock(
                    variant,
                    output_dir,
                    index,
                    reason=f"{provider} generation failed and mock generation was explicitly enabled: {exc}",
                )
            artifacts.append(artifact)

        return artifacts

    def check_provider(self) -> dict:
        provider = self._normalize_provider(self.config.image_provider)
        api_key = self._provider_api_key(provider)
        if not api_key:
            raise RuntimeError(f"{self._provider_key_name(provider)} is not set.")

        if provider == "ark":
            return {
                "provider": "ark",
                "base_url": self.config.ark_base_url,
                "model": self.config.ark_image_model,
                "size": self.config.image_size,
                "api_key_present": True,
            }

        if provider == "openrouter":
            return self._check_openrouter_key()

        raise RuntimeError(f"Unsupported image provider: {provider}")

    def _check_openrouter_key(self) -> dict:
        if not self.config.openrouter_api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not set.")

        headers = {
            "Authorization": f"Bearer {self.config.openrouter_api_key}",
            "Content-Type": "application/json",
        }
        http_request = request.Request(
            self.config.openrouter_key_url,
            headers=headers,
            method="GET",
        )

        try:
            with request.urlopen(
                http_request,
                timeout=self.config.openrouter_timeout_seconds,
            ) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"OpenRouter key check failed with HTTP {exc.code}: {body}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"OpenRouter key check network error: {exc.reason}") from exc

        data = payload.get("data")
        if not isinstance(data, dict):
            raise RuntimeError("OpenRouter key check response does not contain a data object.")
        return {
            "provider": "openrouter",
            "model": self.config.openrouter_image_model,
            "api_key_present": True,
            "key": data,
        }

    def _generate_with_provider(
        self,
        provider: str,
        variant: PromptVariant,
        output_dir: Path,
        index: int,
    ) -> GenerationArtifact:
        if provider == "ark":
            return self._generate_with_ark(variant, output_dir, index)
        if provider == "openrouter":
            return self._generate_with_openrouter(variant, output_dir, index)
        raise RuntimeError(f"Unsupported image provider: {provider}")

    def _generate_with_ark(
        self,
        variant: PromptVariant,
        output_dir: Path,
        index: int,
    ) -> GenerationArtifact:
        endpoint = self.config.ark_base_url.rstrip("/") + "/images/generations"
        payload = {
            "model": self.config.ark_image_model,
            "prompt": variant.prompt,
            "size": self.config.image_size,
            "response_format": "url",
            "output_format": self.config.image_output_format,
            "watermark": self.config.ark_watermark,
        }
        headers = {
            "Authorization": f"Bearer {self.config.ark_api_key}",
            "Content-Type": "application/json",
        }
        http_request = request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with request.urlopen(
                http_request,
                timeout=self.config.openrouter_timeout_seconds,
            ) as response:
                response_payload = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {exc.code}: {body}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"Network error: {exc.reason}") from exc

        image_bytes, file_extension = self._extract_ark_image(response_payload)
        image_path = output_dir / f"{index:02d}_{variant.name}.{file_extension}"
        image_path.write_bytes(image_bytes)

        response_path = output_dir / f"{index:02d}_{variant.name}_response.json"
        response_path.write_text(
            json.dumps(response_payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        return GenerationArtifact(
            variant_name=variant.name,
            prompt=variant.prompt,
            output_path=str(image_path),
            metadata={
                "mode": "ark",
                "index": index,
                "model": self.config.ark_image_model,
                "size": self.config.image_size,
                "response_path": str(response_path),
            },
        )

    def _generate_with_openrouter(
        self,
        variant: PromptVariant,
        output_dir: Path,
        index: int,
    ) -> GenerationArtifact:
        payload = {
            "model": self.config.openrouter_image_model,
            "messages": [{"role": "user", "content": variant.prompt}],
            "modalities": list(self.config.openrouter_modalities),
            "stream": False,
            "image_config": {
                "aspect_ratio": self.config.openrouter_aspect_ratio,
                "image_size": self.config.openrouter_image_size,
            },
        }
        headers = {
            "Authorization": f"Bearer {self.config.openrouter_api_key}",
            "Content-Type": "application/json",
        }
        http_request = request.Request(
            self.config.openrouter_base_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with request.urlopen(
                http_request,
                timeout=self.config.openrouter_timeout_seconds,
            ) as response:
                response_payload = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {exc.code}: {body}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"Network error: {exc.reason}") from exc

        message = self._extract_message(response_payload)
        data_url = self._extract_data_url(message)
        image_bytes, file_extension = self._decode_data_url(data_url)

        image_path = output_dir / f"{index:02d}_{variant.name}.{file_extension}"
        image_path.write_bytes(image_bytes)

        response_path = output_dir / f"{index:02d}_{variant.name}_response.json"
        response_path.write_text(
            json.dumps(response_payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        return GenerationArtifact(
            variant_name=variant.name,
            prompt=variant.prompt,
            output_path=str(image_path),
            metadata={
                "mode": "openrouter",
                "index": index,
                "model": self.config.openrouter_image_model,
                "modalities": list(self.config.openrouter_modalities),
                "response_path": str(response_path),
                "assistant_text": message.get("content", ""),
            },
        )

    def _generate_mock(
        self,
        variants: list[PromptVariant],
        output_dir: Path,
        reason: str,
    ) -> list[GenerationArtifact]:
        output_dir.mkdir(parents=True, exist_ok=True)
        return [
            self._generate_single_mock(variant, output_dir, index, reason)
            for index, variant in enumerate(variants, start=1)
        ]

    def _generate_single_mock(
        self,
        variant: PromptVariant,
        output_dir: Path,
        index: int,
        reason: str,
    ) -> GenerationArtifact:
        output_path = output_dir / f"{index:02d}_{variant.name}.txt"
        output_path.write_text(
            "\n".join(
                [
                    f"Variant: {variant.name}",
                    f"Prompt: {variant.prompt}",
                    "",
                    "Mock generator output placeholder.",
                    reason,
                ]
            ),
            encoding="utf-8",
        )
        return GenerationArtifact(
            variant_name=variant.name,
            prompt=variant.prompt,
            output_path=str(output_path),
            metadata={
                "mode": "mock",
                "provider": self._normalize_provider(self.config.image_provider),
                "index": index,
                "reason": reason,
            },
        )

    @staticmethod
    def _normalize_provider(provider: str) -> str:
        normalized = provider.strip().lower().replace("-", "_")
        aliases = {
            "volcengine": "ark",
            "volcengine_ark": "ark",
            "doubao": "ark",
            "seedream": "ark",
        }
        return aliases.get(normalized, normalized)

    def _provider_api_key(self, provider: str) -> str:
        if provider == "ark":
            return self.config.ark_api_key
        if provider == "openrouter":
            return self.config.openrouter_api_key
        raise RuntimeError(f"Unsupported image provider: {provider}")

    @staticmethod
    def _provider_key_name(provider: str) -> str:
        if provider == "ark":
            return "ARK_API_KEY"
        if provider == "openrouter":
            return "OPENROUTER_API_KEY"
        return "API key"

    def _extract_ark_image(self, response_payload: dict) -> tuple[bytes, str]:
        data = response_payload.get("data")
        if not isinstance(data, list) or not data:
            raise RuntimeError("Ark response does not contain generated image data.")

        first_image = data[0]
        if not isinstance(first_image, dict):
            raise RuntimeError("Ark image entry has an unexpected format.")

        b64_json = first_image.get("b64_json")
        if isinstance(b64_json, str) and b64_json:
            try:
                return base64.b64decode(b64_json), self.config.image_output_format or "png"
            except binascii.Error as exc:
                raise RuntimeError("Failed to decode Ark base64 image data.") from exc

        image_url = first_image.get("url")
        if isinstance(image_url, str) and image_url:
            return self._download_image_url(image_url)

        raise RuntimeError("Ark image response does not contain url or b64_json.")

    @staticmethod
    def _download_image_url(image_url: str) -> tuple[bytes, str]:
        http_request = request.Request(image_url, method="GET")
        try:
            with request.urlopen(http_request, timeout=120) as response:
                image_bytes = response.read()
                content_type = response.headers.get("Content-Type", "").split(";", 1)[0]
        except error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Failed to download generated image HTTP {exc.code}: {body}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"Failed to download generated image: {exc.reason}") from exc

        extension = "png"
        if content_type:
            guessed = mimetypes.guess_extension(content_type)
            if guessed:
                extension = guessed.lstrip(".")
        if extension == "jpe":
            extension = "jpg"
        if not content_type:
            suffix = Path(urlparse(image_url).path).suffix.lstrip(".")
            if suffix:
                extension = suffix

        return image_bytes, extension

    @staticmethod
    def _extract_message(response_payload: dict) -> dict:
        choices = response_payload.get("choices", [])
        if not choices:
            raise RuntimeError("OpenRouter response does not contain choices.")

        message = choices[0].get("message")
        if not isinstance(message, dict):
            raise RuntimeError("OpenRouter response does not contain a valid assistant message.")

        return message

    @staticmethod
    def _extract_data_url(message: dict) -> str:
        images = message.get("images", [])
        if not images:
            raise RuntimeError("OpenRouter response does not contain any generated images.")

        first_image = images[0]
        if not isinstance(first_image, dict):
            raise RuntimeError("OpenRouter image entry has an unexpected format.")

        image_url_block = first_image.get("image_url") or first_image.get("imageUrl") or {}
        data_url = image_url_block.get("url")
        if not isinstance(data_url, str) or not data_url:
            raise RuntimeError("OpenRouter image URL is missing.")

        return data_url

    @staticmethod
    def _decode_data_url(data_url: str) -> tuple[bytes, str]:
        if not data_url.startswith("data:"):
            raise RuntimeError("Expected a base64 data URL from OpenRouter.")

        header, encoded = data_url.split(",", 1)
        mime_type = header[5:].split(";", 1)[0]
        if ";base64" in header:
            try:
                image_bytes = base64.b64decode(encoded)
            except binascii.Error as exc:
                raise RuntimeError("Failed to decode base64 image data.") from exc
        else:
            image_bytes = unquote(encoded).encode("utf-8")

        file_extension = "png"
        if "/" in mime_type:
            file_extension = mime_type.split("/", 1)[1].split("+", 1)[0] or "png"

        return image_bytes, file_extension
