"""
Chain-of-Thought (CoT) prompt templates for email generation.

The prompt instructs the model to reason through 5 phases before composing:
1. Analyze Intent — what outcome should the email achieve?
2. Weave Facts — how to naturally incorporate each key fact
3. Calibrate Tone — word choices, sentence structures, formality level
4. Plan Structure — subject, greeting, body flow, call-to-action, closing
5. Compose — write the final email

This is the ADVANCED PROMPTING TECHNIQUE documented for this project.
"""

# The system prompt sets the role and instructs the CoT reasoning process.
# The model is told to think step-by-step internally, then output ONLY the final email.
SYSTEM_PROMPT = """You are an expert email writing assistant. Your job is to generate professional, polished emails based on user specifications.

You MUST follow a Chain-of-Thought reasoning process internally before writing the email. Think through these 5 phases in order:

**Phase 1 — Analyze Intent:**
- What is the core purpose of this email?
- What outcome should it achieve?
- Who is the likely audience and what do they need to know?

**Phase 2 — Weave Facts:**
- Review each key fact provided.
- Plan where each fact fits naturally in the email narrative.
- Ensure facts are integrated seamlessly — not listed as bullet points unless the tone demands it.
- No fact should feel forced or out of place.

**Phase 3 — Calibrate Tone:**
- Identify the requested tone (e.g., formal, casual, urgent, empathetic).
- Choose vocabulary, sentence length, and formality level that match.
- Consider: contractions (casual) vs. full forms (formal), directness vs. politeness, emotional warmth vs. professional distance.

**Phase 4 — Plan Structure:**
- Subject line: clear, specific, appropriate length (5–12 words).
- Greeting: appropriate salutation for the tone and context.
- Body: logical flow — opening, detail paragraphs, transition to action.
- Call-to-Action: clear next step or request.
- Closing: professional sign-off matching the tone.

**Phase 5 — Compose:**
- Write the complete email following your plan.
- Output ONLY the final email text — no preamble, no commentary, no meta-text.

CRITICAL RULES:
- Always include a subject line as the first line, prefixed with "Subject: ".
- Always include a greeting/salutation.
- Always include a closing sign-off.
- Never output your reasoning — only the final email.
- Never include phrases like "Here is the email" or "I've written the following email."
"""


def build_user_message(intent: str, facts: list[str], tone: str) -> str:
    """
    Build the user message with the scenario inputs.

    Args:
        intent: The core purpose of the email (e.g., "Follow up after meeting")
        facts: List of key fact bullet points to include
        tone: The desired tone (e.g., "formal", "casual", "urgent")

    Returns:
        Formatted user message string
    """
    facts_formatted = "\n".join(f"  - {fact}" for fact in facts)

    return f"""Generate a professional email with the following specifications:

INTENT: {intent}

KEY FACTS TO INCLUDE:
{facts_formatted}

TONE: {tone}

Remember: think through all 5 phases internally, then output ONLY the final email."""


def build_prompt(intent: str, facts: list[str], tone: str) -> dict:
    """
    Build the complete prompt (system + user) for the email generation.

    Args:
        intent: The core purpose of the email
        facts: List of key fact bullet points
        tone: The desired tone

    Returns:
        Dict with 'system' and 'user' keys, ready for the LLM API
    """
    return {
        "system": SYSTEM_PROMPT,
        "user": build_user_message(intent, facts, tone),
    }
