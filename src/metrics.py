"""
Custom Evaluation Metrics for Email Generation Assistant.

Three custom metrics tailored specifically to evaluate professional email quality:

1. Fact Inclusion Score (FIS) — Semantic similarity-based
   Measures whether each key fact is semantically present in the generated email.
   Uses sentence-transformers embeddings + cosine similarity.
   Deterministic, fast, captures paraphrased content.

2. Tone Adherence Score (TAS) — LLM-as-a-Judge
   Evaluates how well the generated email matches the requested tone.
   Uses a separate LLM call with a structured rubric.
   Handles subjective assessment of style, formality, and emotional register.

3. Structural Completeness Score (SCS) — Rule-based
   Checks for the presence of 6 professional email structural elements:
   Subject line, Greeting, Body paragraphs, Call-to-action, Closing, Signature.
   Fast, deterministic, transparent.
"""

import re
import time
from typing import Optional

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from config import (
    FIS_SIMILARITY_THRESHOLD,
    JUDGE_MODEL_PROVIDER,
    JUDGE_MODEL,
    GEMINI_API_KEY,
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
)


def _split_into_sentences(text: str) -> list[str]:
    """Split text into sentences using basic regex."""
    # Remove the "Subject: " prefix if present for cleaner sentence splitting
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if len(s.strip()) > 5]


class FactInclusionScore:
    """
    CUSTOM METRIC 1: Fact Inclusion Score (FIS)

    Definition: The percentage of key facts that are semantically present
    in the generated email. A fact is considered "included" if its maximum
    cosine similarity to any sentence in the email exceeds a threshold.

    Implementation: Uses sentence-transformers (all-MiniLM-L6-v2) for
    embedding generation and cosine similarity for matching.

    Score range: 0.0 to 1.0 (percentage expressed as decimal)
    """

    def __init__(self, threshold: float = FIS_SIMILARITY_THRESHOLD):
        """
        Args:
            threshold: Cosine similarity threshold (0.0–1.0) for a fact
                       to be considered "included". Default 0.75.
        """
        self.threshold = threshold
        self._model: Optional[SentenceTransformer] = None

    @property
    def model(self) -> SentenceTransformer:
        """Lazy-load the embedding model."""
        if self._model is None:
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
        return self._model

    def score(self, generated_email: str, facts: list[str]) -> float:
        """
        Compute the Fact Inclusion Score.

        Args:
            generated_email: The LLM-generated email text
            facts: List of key fact strings to check for

        Returns:
            Score from 0.0 to 1.0 (e.g., 0.8 = 80% of facts included)
        """
        if not facts:
            return 1.0

        sentences = _split_into_sentences(generated_email)
        if not sentences:
            return 0.0

        # Embed all email sentences and all facts
        sentence_embeddings = self.model.encode(sentences)
        fact_embeddings = self.model.encode(facts)

        included_count = 0

        for fact_emb in fact_embeddings:
            # Compute cosine similarity of this fact against all sentences
            similarities = cosine_similarity(
                fact_emb.reshape(1, -1), sentence_embeddings
            )[0]
            max_sim = float(np.max(similarities))

            if max_sim >= self.threshold:
                included_count += 1

        return included_count / len(facts)


class ToneAdherenceScore:
    """
    CUSTOM METRIC 2: Tone Adherence Score (TAS)

    Definition: Evaluates how accurately the generated email reflects the
    requested tone, on a scale of 0–100. Uses an LLM-as-a-Judge approach
    with a structured rubric.

    The judge evaluates:
    - Formality level matches the request
    - Word choice aligns with the tone
    - Sentence structure is appropriate
    - Emotional register is correct
    - Tone consistency throughout the email

    Score range: 0 to 100 (integer)
    """

    # Structured rubric for the judge
    JUDGE_SYSTEM_PROMPT = """You are an expert evaluator of professional email tone and style. Your task is to judge how well a generated email matches a requested tone.

Evaluate the email on these 5 dimensions, each worth up to 20 points:

1. **Formality Level** (0-20): Does the formality (casual vs. formal language) match the requested tone?
2. **Word Choice** (0-20): Are the vocabulary, phrasing, and expressions appropriate for the tone?
3. **Sentence Structure** (0-20): Do sentence lengths and complexity match tone expectations (e.g., short for urgent, varied for casual)?
4. **Emotional Register** (0-20): Is the emotional quality (warmth, urgency, empathy, confidence) correct?
5. **Tone Consistency** (0-20): Is the tone maintained consistently throughout the email?

Output ONLY a JSON object with this exact structure (no other text):
{
  "formality_level": <0-20>,
  "word_choice": <0-20>,
  "sentence_structure": <0-20>,
  "emotional_register": <0-20>,
  "tone_consistency": <0-20>,
  "total_score": <sum of above, 0-100>,
  "brief_justification": "<1-2 sentences explaining the score>"
}"""

    def __init__(self):
        self._gemini_client = None
        self._deepseek_client = None

    def score(self, generated_email: str, tone: str, intent: str) -> int:
        """
        Score the tone adherence of a generated email.

        Args:
            generated_email: The LLM-generated email text
            tone: The requested tone (e.g., "formal", "casual")
            intent: The email's intent (provides context for the judge)

        Returns:
            Integer score from 0 to 100
        """
        user_prompt = f"""Requested Tone: {tone}
Email Intent: {intent}

Generated Email:
---
{generated_email}
---

Evaluate the email above against the requested tone "{tone}". Output ONLY the JSON."""

        result = self._call_judge(user_prompt)
        return min(100, max(0, result.get("total_score", 0)))

    def score_with_breakdown(
        self, generated_email: str, tone: str, intent: str
    ) -> dict:
        """
        Score tone adherence and return the full breakdown.

        Returns:
            Dict with individual dimension scores + total + justification
        """
        user_prompt = f"""Requested Tone: {tone}
Email Intent: {intent}

Generated Email:
---
{generated_email}
---

Evaluate the email above against the requested tone "{tone}". Output ONLY the JSON."""

        return self._call_judge(user_prompt)

    def _call_judge(self, user_prompt: str, retries: int = 2) -> dict:
        """Call the judge LLM and parse the JSON response."""
        last_error = None

        for attempt in range(retries + 1):
            try:
                if JUDGE_MODEL_PROVIDER == "gemini":
                    return self._judge_via_gemini(user_prompt)
                else:
                    return self._judge_via_deepseek(user_prompt)
            except Exception as e:
                last_error = e
                if attempt < retries:
                    time.sleep(2 ** attempt)

        print(f"  [WARN] Tone judge failed after {retries + 1} attempts: {last_error}")
        # Fallback: return a neutral score
        return {
            "formality_level": 10,
            "word_choice": 10,
            "sentence_structure": 10,
            "emotional_register": 10,
            "tone_consistency": 10,
            "total_score": 50,
            "brief_justification": f"Judge evaluation failed: {str(last_error)}",
        }

    def _judge_via_gemini(self, user_prompt: str) -> dict:
        """Use Gemini as the judge."""
        from google import genai

        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=JUDGE_MODEL,
            contents=f"{self.JUDGE_SYSTEM_PROMPT}\n\n{user_prompt}",
        )
        return self._parse_judge_response(response.text)

    def _judge_via_deepseek(self, user_prompt: str) -> dict:
        """Use DeepSeek as the judge via OpenAI-compatible API."""
        from openai import OpenAI

        client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=f"{DEEPSEEK_BASE_URL}/v1")
        response = client.chat.completions.create(
            model="deepseek-v4-pro",
            messages=[
                {"role": "system", "content": self.JUDGE_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,
            max_tokens=512,
        )
        content = response.choices[0].message.content
        return self._parse_judge_response(content or "{}")

    @staticmethod
    def _parse_judge_response(text: str) -> dict:
        """Extract JSON from the judge's response."""
        import json

        text = text.strip()

        # Try direct JSON parse first
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        # Try to find bare JSON object
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass

        raise ValueError(f"Could not parse judge response as JSON: {text[:200]}")


class StructuralCompletenessScore:
    """
    CUSTOM METRIC 3: Structural Completeness Score (SCS)

    Definition: Evaluates whether the generated email contains all expected
    structural elements of a professional email.

    6 elements checked (each worth 1 point, normalized to 0–1):
    1. Subject line — "Subject:" prefix or clear subject
    2. Greeting/Salutation — "Dear X", "Hi X", "Hello X", etc.
    3. Body paragraphs — At least one substantive paragraph (20+ words)
    4. Call-to-action — Action-oriented language or clear next step
    5. Closing/Sign-off — "Best regards", "Sincerely", "Cheers", etc.
    6. Signature — Name placeholder or actual name

    Score range: 0.0 to 1.0 (fraction of elements present)
    """

    # Scoring weight per element (all equal by default)
    ELEMENTS = [
        "subject_line",
        "greeting",
        "body_paragraphs",
        "call_to_action",
        "closing",
        "signature",
    ]

    # Patterns for detection
    SUBJECT_PATTERN = re.compile(
        r'^Subject\s*:\s*.+', re.IGNORECASE | re.MULTILINE
    )
    GREETING_PATTERNS = [
        re.compile(r'\b(Dear|Hi|Hello|Hey|Greetings)\s+\w+', re.IGNORECASE),
        re.compile(r'\b(Good\s+(morning|afternoon|evening))\b', re.IGNORECASE),
    ]
    CTA_PATTERNS = [
        re.compile(r'\b(please|let me know|I look forward|would you|reach out|'
                   r'get back to me|I await|kindly|RSVP|respond by|confirm)\b',
                   re.IGNORECASE),
        re.compile(r'\?'),
    ]
    CLOSING_PATTERNS = [
        re.compile(r'\b(Best\s+regards|Sincerely|Thank\s+you|Warm\s+regards|'
                   r'Best|Cheers|Yours\s+(truly|sincerely|faithfully)|'
                   r'Looking\s+forward|All\s+the\s+best|Regards|'
                   r'Warmly|Take\s+care)\b', re.IGNORECASE),
    ]
    SIGNATURE_PATTERNS = [
        re.compile(r'\[Your\s+Name\]|\[Name\]|\[Sender\]', re.IGNORECASE),
        re.compile(r'^.+\n[^\n]+$', re.MULTILINE),  # Any name-like line at end
    ]

    def score(self, generated_email: str) -> float:
        """
        Compute the Structural Completeness Score.

        Args:
            generated_email: The LLM-generated email text

        Returns:
            Score from 0.0 to 1.0
        """
        details = self.score_with_details(generated_email)
        return sum(details.values()) / len(self.ELEMENTS)

    def score_with_details(self, generated_email: str) -> dict:
        """
        Compute SCS and return which elements were found.

        Returns:
            Dict mapping element name to 0 (missing) or 1 (present)
        """
        return {
            "subject_line": int(self._has_subject(generated_email)),
            "greeting": int(self._has_greeting(generated_email)),
            "body_paragraphs": int(self._has_body(generated_email)),
            "call_to_action": int(self._has_cta(generated_email)),
            "closing": int(self._has_closing(generated_email)),
            "signature": int(self._has_signature(generated_email)),
        }

    # --- Detection methods ---

    def _has_subject(self, text: str) -> bool:
        """Check for a subject line."""
        if self.SUBJECT_PATTERN.search(text):
            subject = self.SUBJECT_PATTERN.search(text).group()
            # Subject should be 3+ chars after "Subject: "
            return len(subject.split(":", 1)[1].strip()) >= 3
        # Fallback: first line looks like a subject (short, no greeting)
        first_line = text.strip().split("\n")[0].strip()
        return 3 <= len(first_line) <= 120 and not any(
            p.search(first_line) for p in self.GREETING_PATTERNS
        )

    def _has_greeting(self, text: str) -> bool:
        """Check for a greeting/salutation."""
        for pattern in self.GREETING_PATTERNS:
            if pattern.search(text):
                return True
        return False

    def _has_body(self, text: str) -> bool:
        """Check for substantive body paragraph(s)."""
        # Remove subject line for body analysis
        body_text = self.SUBJECT_PATTERN.sub("", text).strip()
        # Split into paragraphs
        paragraphs = [p.strip() for p in body_text.split("\n\n") if p.strip()]
        # Need at least one paragraph with 20+ words
        return any(len(p.split()) >= 20 for p in paragraphs)

    def _has_cta(self, text: str) -> bool:
        """Check for call-to-action or next-step language."""
        for pattern in self.CTA_PATTERNS:
            if pattern.search(text):
                return True
        return False

    def _has_closing(self, text: str) -> bool:
        """Check for a closing sign-off."""
        for pattern in self.CLOSING_PATTERNS:
            if pattern.search(text):
                return True
        return False

    def _has_signature(self, text: str) -> bool:
        """Check for signature / sender name."""
        # Check for placeholder
        for pattern in self.SIGNATURE_PATTERNS[:1]:
            if pattern.search(text):
                return True
        # Check for a name-like line near the end (after closing)
        lines = text.strip().split("\n")
        closing_idx = None
        for i, line in enumerate(lines):
            for pattern in self.CLOSING_PATTERNS:
                if pattern.search(line):
                    closing_idx = i
                    break
            if closing_idx is not None:
                break
        if closing_idx is not None and closing_idx + 1 < len(lines):
            # Line after closing should be a name (1-4 words, no punctuation)
            sig_line = lines[closing_idx + 1].strip()
            words = sig_line.split()
            return 1 <= len(words) <= 5 and not any(
                c in sig_line for c in [",", ".", "!", "?"]
            )
        return False
