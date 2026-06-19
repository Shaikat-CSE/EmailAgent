"""
Email Generator — unified interface for Gemini and DeepSeek LLMs.

Uses Chain-of-Thought prompting from prompt_templates.py.
Supports two providers: "gemini" (Google Gemini) and "deepseek" (DeepSeek via OpenAI-compatible API).
"""

import time
from typing import Literal

from google import genai
from openai import OpenAI

from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
)
from src.prompt_templates import build_prompt

Provider = Literal["gemini", "deepseek"]


class EmailGenerator:
    """
    Generates professional emails using an LLM with Chain-of-Thought prompting.

    Supports Google Gemini and DeepSeek as backend providers.
    """

    def __init__(self):
        """Initialize API clients for both providers."""
        self._gemini_client = None
        self._deepseek_client = None

    @property
    def gemini_client(self):
        if self._gemini_client is None:
            if not GEMINI_API_KEY:
                raise ValueError(
                    "GEMINI_API_KEY not set. Add it to your .env file."
                )
            self._gemini_client = genai.Client(api_key=GEMINI_API_KEY)
        return self._gemini_client

    @property
    def deepseek_client(self):
        if self._deepseek_client is None:
            if not DEEPSEEK_API_KEY:
                raise ValueError(
                    "DEEPSEEK_API_KEY not set. Add it to your .env file."
                )
            self._deepseek_client = OpenAI(
                api_key=DEEPSEEK_API_KEY,
                base_url=f"{DEEPSEEK_BASE_URL}/v1",
            )
        return self._deepseek_client

    def generate(
        self,
        intent: str,
        facts: list[str],
        tone: str,
        provider: Provider = "gemini",
        retries: int = 2,
    ) -> str:
        """
        Generate a professional email based on intent, facts, and tone.

        Args:
            intent: Core purpose of the email
            facts: Key facts to include
            tone: Desired tone (formal, casual, urgent, etc.)
            provider: "gemini" or "deepseek"
            retries: Number of retry attempts on failure

        Returns:
            Generated email text (with Subject line, greeting, body, closing)
        """
        prompt = build_prompt(intent, facts, tone)

        if provider == "gemini":
            return self._generate_gemini(prompt, retries)
        elif provider == "deepseek":
            return self._generate_deepseek(prompt, retries)
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def _generate_gemini(self, prompt: dict, retries: int) -> str:
        """Generate email using Google Gemini API."""
        last_error = None

        for attempt in range(retries + 1):
            try:
                response = self.gemini_client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=f"{prompt['system']}\n\n{prompt['user']}",
                )
                return self._clean_output(response.text)

            except Exception as e:
                last_error = e
                if attempt < retries:
                    wait = 2 ** attempt
                    time.sleep(wait)

        raise RuntimeError(
            f"Gemini API call failed after {retries + 1} attempts: {last_error}"
        )

    def _generate_deepseek(self, prompt: dict, retries: int) -> str:
        """Generate email using DeepSeek via OpenAI-compatible API."""
        last_error = None

        for attempt in range(retries + 1):
            try:
                response = self.deepseek_client.chat.completions.create(
                    model=DEEPSEEK_MODEL,
                    messages=[
                        {"role": "system", "content": prompt["system"]},
                        {"role": "user", "content": prompt["user"]},
                    ],
                    temperature=0.7,
                    max_tokens=1024,
                )
                content = response.choices[0].message.content
                return self._clean_output(content or "")

            except Exception as e:
                last_error = e
                if attempt < retries:
                    wait = 2 ** attempt
                    time.sleep(wait)

        raise RuntimeError(
            f"DeepSeek API call failed after {retries + 1} attempts: {last_error}"
        )

    @staticmethod
    def _clean_output(text: str) -> str:
        """
        Clean the generated output:
        - Strip leading/trailing whitespace
        - Remove common preamble phrases the model might add despite instructions
        """
        text = text.strip()

        # Remove common preamble phrases
        preamble_patterns = [
            "Here is the email:",
            "Here's the email:",
            "Here is the generated email:",
            "Here's the generated email:",
            "I've written the following email:",
            "I have written the following email:",
            "Below is the email:",
            "The email is as follows:",
        ]
        for pattern in preamble_patterns:
            if text.lower().startswith(pattern.lower()):
                text = text[len(pattern):].strip()
                break

        return text