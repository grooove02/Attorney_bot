from __future__ import annotations

from openai import AsyncOpenAI

from .config import settings
from .legal_prompts import SYSTEM_PROMPT, ISSUE_PROMPT, SUMMARY_PROMPT

client = AsyncOpenAI(api_key=settings.openai_api_key)


def _source_block(hits) -> str:
    if not hits:
        return "No document sources were retrieved."

    parts = []
    for hit in hits:
        page = f", p. {hit.page}" if hit.page else ""
        parts.append(
            f"[Source: {hit.document_name}{page}]\n{hit.text}"
        )
    return "\n\n".join(parts)


async def generate_answer(
    question: str,
    hits,
    history: list[tuple[str, str]],
) -> str:
    history_text = "\n".join(f"{role}: {content}" for role, content in history)

    prompt = f"""
USER QUESTION:
{question}

RECENT CASE CONVERSATION:
{history_text or "No previous conversation."}

RETRIEVED DOCUMENT EVIDENCE:
{_source_block(hits)}

Answer using the retrieved evidence when it is relevant. Clearly distinguish
document facts from general legal information. If the evidence is insufficient,
say what is missing.
"""

    response = await client.responses.create(
        model=settings.openai_model,
        instructions=SYSTEM_PROMPT,
        input=prompt,
    )
    return response.output_text


async def analyze_issues(hits) -> str:
    prompt = f"{ISSUE_PROMPT}\n\nCASE MATERIAL:\n{_source_block(hits)}"
    response = await client.responses.create(
        model=settings.openai_model,
        instructions=SYSTEM_PROMPT,
        input=prompt,
    )
    return response.output_text


async def summarize_case(hits) -> str:
    prompt = f"{SUMMARY_PROMPT}\n\nCASE MATERIAL:\n{_source_block(hits)}"
    response = await client.responses.create(
        model=settings.openai_model,
        instructions=SYSTEM_PROMPT,
        input=prompt,
    )
    return response.output_text
