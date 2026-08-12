from __future__ import annotations

import asyncio
from pathlib import Path

from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from . import database as db
from .ai_service import generate_answer, analyze_issues, summarize_case
from .config import settings
from .document_service import extract_pdf, extract_text, chunk_pages
from .retrieval import retrieve

router = Router()

selected_case: dict[int, int] = {}


DISCLAIMER = (
    "⚖️ LexPilot AI is a research and document-analysis tool, not a lawyer. "
    "Its output may be inaccurate and must be verified against current authoritative sources "
    "and the applicable jurisdiction."
)


def get_selected(user_id: int) -> int | None:
    return selected_case.get(user_id)


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "⚖️ <b>LexPilot AI</b>\n\n"
        "An AI research assistant for legal professionals.\n\n"
        "I can analyze case documents, retrieve relevant passages, summarize files, "
        "spot potential issues, and answer questions using your case workspace.\n\n"
        "<b>Quick start</b>\n"
        "<code>/newcase Contract Review</code>\n"
        "then upload a PDF/TXT and use <code>/ask</code>.\n\n"
        f"{DISCLAIMER}",
        parse_mode="HTML",
    )


@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "<b>Commands</b>\n\n"
        "/newcase &lt;name&gt; — create a case\n"
        "/cases — list your cases\n"
        "/case &lt;id&gt; — select a case\n"
        "/ask &lt;question&gt; — ask about the case\n"
        "/summary — summarize case documents\n"
        "/issues — spot potential legal issues\n"
        "/clear — clear recent conversation\n\n"
        "Upload a PDF or TXT after selecting a case.",
        parse_mode="HTML",
    )


@router.message(Command("newcase"))
async def new_case(message: Message):
    name = message.text.partition(" ")[2].strip()
    if not name:
        await message.answer("Usage: <code>/newcase Employment Agreement Review</code>", parse_mode="HTML")
        return

    case_id = await db.create_case(message.from_user.id, name[:120])
    selected_case[message.from_user.id] = case_id
    await message.answer(f"✅ Case <b>#{case_id}</b> created and selected: <b>{name}</b>", parse_mode="HTML")


@router.message(Command("cases"))
async def cases(message: Message):
    rows = await db.list_cases(message.from_user.id)
    if not rows:
        await message.answer("No cases yet. Create one with /newcase.")
        return

    selected = get_selected(message.from_user.id)
    text = ["<b>Your cases</b>"]
    for case_id, name in rows:
        marker = " ◀ selected" if case_id == selected else ""
        text.append(f"#{case_id} — {name}{marker}")
    text.append("\nUse <code>/case ID</code> to switch.")
    await message.answer("\n".join(text), parse_mode="HTML")


@router.message(Command("case"))
async def select_case(message: Message):
    raw = message.text.partition(" ")[2].strip()
    if not raw.isdigit():
        await message.answer("Usage: <code>/case 12</code>", parse_mode="HTML")
        return

    case = await db.get_case(message.from_user.id, int(raw))
    if not case:
        await message.answer("Case not found.")
        return

    selected_case[message.from_user.id] = int(raw)
    await message.answer(f"📁 Selected case <b>#{case[0]}</b>: {case[1]}", parse_mode="HTML")


@router.message(F.document)
async def document_upload(message: Message, bot):
    case_id = get_selected(message.from_user.id)
    if not case_id:
        await message.answer("Create/select a case first with /newcase or /case.")
        return

    document = message.document
    filename = document.file_name or "uploaded_file"
    suffix = Path(filename).suffix.lower()

    if suffix not in {".pdf", ".txt"}:
        await message.answer("For this demo, upload a PDF or TXT file.")
        return

    if document.file_size and document.file_size > settings.max_file_mb * 1024 * 1024:
        await message.answer(f"File is too large. Maximum: {settings.max_file_mb} MB.")
        return

    await message.answer("📥 Reading document…")
    tg_file = await bot.get_file(document.file_id)
    from io import BytesIO
    buffer = BytesIO()
    await bot.download_file(tg_file.file_path, buffer)
    data = buffer.getvalue()

    try:
        pages = extract_pdf(data) if suffix == ".pdf" else extract_text(data)
        chunks = chunk_pages(pages)
        if not chunks:
            await message.answer("I couldn't extract readable text from that file.")
            return

        doc_id = await db.add_document(case_id, filename)
        await db.add_chunks(case_id, doc_id, chunks)
        await message.answer(
            f"✅ <b>{filename}</b> indexed.\n"
            f"Created {len(chunks)} searchable chunks.\n\n"
            "You can now use /ask, /summary or /issues.",
            parse_mode="HTML",
        )
    except Exception as exc:
        await message.answer(f"Document processing failed: {type(exc).__name__}")


async def _hits(user_id: int, query: str):
    case_id = get_selected(user_id)
    if not case_id:
        return None, []

    rows = await db.get_chunks(case_id)
    return case_id, retrieve(query, rows, settings.max_context_chunks)


@router.message(Command("ask"))
async def ask(message: Message):
    question = message.text.partition(" ")[2].strip()
    if not question:
        await message.answer("Usage: <code>/ask What are the termination provisions?</code>", parse_mode="HTML")
        return

    case_id, hits = await _hits(message.from_user.id, question)
    if not case_id:
        await message.answer("Select a case first.")
        return
    if not hits:
        await message.answer("No relevant document passages were found. Upload a document or ask a broader question.")
        return

    await message.answer("🔎 Retrieving evidence and generating analysis…")
    history = await db.recent_messages(message.from_user.id, case_id)
    try:
        answer = await generate_answer(question, hits, history)
        await db.add_message(message.from_user.id, case_id, "user", question)
        await db.add_message(message.from_user.id, case_id, "assistant", answer)
        await message.answer(f"{answer}\n\n{DISCLAIMER}")
    except Exception as exc:
        await message.answer(f"AI request failed: {type(exc).__name__}")


@router.message(Command("issues"))
async def issues(message: Message):
    case_id = get_selected(message.from_user.id)
    if not case_id:
        await message.answer("Select a case first.")
        return
    rows = await db.get_chunks(case_id)
    hits = retrieve("claims obligations parties dates breaches evidence jurisdiction", rows, settings.max_context_chunks)
    if not hits:
        await message.answer("Upload case documents first.")
        return

    await message.answer("🧭 Spotting potential issues…")
    try:
        result = await analyze_issues(hits)
        await message.answer(f"{result}\n\n{DISCLAIMER}")
    except Exception as exc:
        await message.answer(f"Analysis failed: {type(exc).__name__}")


@router.message(Command("summary"))
async def summary(message: Message):
    case_id = get_selected(message.from_user.id)
    if not case_id:
        await message.answer("Select a case first.")
        return
    rows = await db.get_chunks(case_id)
    if not rows:
        await message.answer("Upload case documents first.")
        return

    # For a portfolio demo, retrieve broadly around the most common case-summary concepts.
    hits = retrieve("parties facts dates claims obligations events agreement", rows, settings.max_context_chunks)
    await message.answer("📝 Building a case summary…")
    try:
        result = await summarize_case(hits)
        await message.answer(f"{result}\n\n{DISCLAIMER}")
    except Exception as exc:
        await message.answer(f"Summary failed: {type(exc).__name__}")


@router.message(Command("clear"))
async def clear(message: Message):
    # Conversation persistence is deliberately case-scoped in this demo.
    selected_case.pop(message.from_user.id, None)
    await message.answer("🧹 Active case selection cleared.")
