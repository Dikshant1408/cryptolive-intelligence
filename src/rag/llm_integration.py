from typing import Optional, Dict, Any, List
import json
import logging
from dataclasses import dataclass
from enum import Enum

from openai import OpenAI
import anthropic


logger = logging.getLogger(__name__)


# =================================================
# Provider Configuration
# =================================================
class LLMProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


@dataclass(frozen=True)
class LLMConfig:
    provider: LLMProvider
    api_key: str
    model: str
    temperature: float = 0.7
    max_tokens: Optional[int] = 1024


# =================================================
# LLM Integration
# =================================================
class LLMIntegration:
    def __init__(self, config: LLMConfig):
        self.config = config

        if config.provider == LLMProvider.OPENAI:
            self.client = OpenAI(api_key=config.api_key)

        elif config.provider == LLMProvider.ANTHROPIC:
            self.client = anthropic.Anthropic(api_key=config.api_key)

        else:
            raise ValueError(f"Unsupported LLM provider: {config.provider}")

        logger.info("LLM initialized | provider=%s | model=%s",
                    config.provider.value, config.model)

    # -------------------------------------------------
    # Core Generation
    # -------------------------------------------------
    def generate_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
    ) -> str:
        try:
            if self.config.provider == LLMProvider.OPENAI:
                return self._openai_generate(prompt, system_message)

            if self.config.provider == LLMProvider.ANTHROPIC:
                return self._anthropic_generate(prompt, system_message)

            raise RuntimeError("Unsupported provider")

        except Exception:
            logger.exception("LLM generation failed")
            raise

    # -------------------------------------------------
    # OpenAI
    # -------------------------------------------------
    def _openai_generate(
        self,
        prompt: str,
        system_message: Optional[str],
    ) -> str:
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

        return response.choices[0].message.content.strip()

    # -------------------------------------------------
    # Anthropic
    # -------------------------------------------------
    def _anthropic_generate(
        self,
        prompt: str,
        system_message: Optional[str],
    ) -> str:
        messages = []

        if system_message:
            messages.append({
                "role": "system",
                "content": system_message
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        response = self.client.messages.create(
            model=self.config.model,
            messages=messages,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

        return response.content[0].text.strip()

    # -------------------------------------------------
    # Utilities
    # -------------------------------------------------
    def batch_generate(
        self,
        prompts: List[str],
        system_message: Optional[str] = None,
    ) -> List[str]:
        return [
            self.generate_response(p, system_message)
            for p in prompts
        ]

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        prompt = (
            "Analyze the sentiment of the following text.\n"
            "Return STRICT JSON only:\n"
            "{ \"sentiment\": \"positive|negative|neutral\", \"confidence\": 0-1 }\n\n"
            f"Text:\n{text}"
        )

        raw = self.generate_response(prompt)

        return self._safe_json_parse(
            raw,
            fallback={"sentiment": "neutral", "confidence": 0.0}
        )

    def summarize_text(self, text: str, max_length: int = 100) -> str:
        prompt = (
            f"Summarize the following text in no more than {max_length} words:\n\n{text}"
        )
        return self.generate_response(prompt)

    def extract_keywords(
        self,
        text: str,
        num_keywords: int = 5,
    ) -> List[str]:
        prompt = (
            f"Extract the top {num_keywords} keywords.\n"
            "Return STRICT JSON only:\n"
            "{ \"keywords\": [\"...\"] }\n\n"
            f"Text:\n{text}"
        )

        raw = self.generate_response(prompt)
        parsed = self._safe_json_parse(raw, fallback={"keywords": []})
        return parsed.get("keywords", [])

    # -------------------------------------------------
    # Safe JSON Parsing
    # -------------------------------------------------
    @staticmethod
    def _safe_json_parse(
        text: str,
        fallback: Dict[str, Any],
    ) -> Dict[str, Any]:
        try:
            return json.loads(text)
        except Exception:
            logger.warning("Failed to parse JSON from LLM output")
            return fallback
