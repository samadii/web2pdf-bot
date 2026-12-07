import asyncio
import hashlib
import io
import logging
import os
import re
from urllib.parse import urlparse

import pywebpdf
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

BOT_TOKEN = os.environ.get("BOT_TOKEN")
API_ID = os.environ.get("API_ID")
API_HASH = os.environ.get("API_HASH")

if not all((BOT_TOKEN, API_ID, API_HASH)):
    raise RuntimeError("BOT_TOKEN, API_ID and API_HASH environment variables are required.")

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
LOGGER = logging.getLogger("web2pdf")
CONVERSION_LIMIT = asyncio.Semaphore(2)

Bot = Client(
    "Web2PDF-Bot",
    bot_token=BOT_TOKEN,
    api_id=int(API_ID),
    api_hash=API_HASH,
)

START_TXT = """
Hi {}, I am web2pdf Bot.

> `I can convert webpages to PDF.`

Send an HTTP or HTTPS URL to get started.
"""

START_BTN = InlineKeyboardMarkup(
    [[InlineKeyboardButton("Source Code", url="https://github.com/Soebb/web2pdf-bot")]]
)


def make_filename(url: str) -> str:
    parsed = urlparse(url)
    label = re.sub(r"[^a-zA-Z0-9._-]+", "-", f"{parsed.hostname or 'webpage'}-{parsed.path}")
    label = label.strip(".-_")[:70] or "webpage"
    suffix = hashlib.sha256(url.encode("utf-8")).hexdigest()[:10]
    return f"{label}-{suffix}.pdf"


@Bot.on_message(filters.private & filters.command(["start"]))
async def start(_, message):
    await message.reply_text(
        START_TXT.format(message.from_user.mention),
        disable_web_page_preview=True,
        reply_markup=START_BTN,
    )


@Bot.on_message(filters.private & filters.text & ~filters.command(["start"]))
async def webtopdf(_, message):
    url = message.text.strip()
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return await message.reply_text("Please send a valid HTTP or HTTPS URL.")

    if len(url) > 2048:
        return await message.reply_text("The URL is too long.")

    status = await message.reply_text("Processing…")
    try:
        async with CONVERSION_LIMIT:
            pdf_bytes = await pywebpdf.save_pdf(url=url, timeout=60)

        filename = make_filename(url)
        document = io.BytesIO(pdf_bytes)
        document.name = filename
        await message.reply_document(document=document, file_name=filename)
        await status.delete()
    except pywebpdf.InvalidInputError as exc:
        await status.edit_text(f"Invalid input: {exc}")
    except pywebpdf.PyWebPDFError as exc:
        LOGGER.info("PDF conversion failed for %s: %s", parsed.hostname, exc)
        await status.edit_text("The webpage could not be converted to PDF. It may be unavailable or timed out.")
    except Exception:
        LOGGER.exception("Unexpected error while processing %s", parsed.hostname)
        await status.edit_text("Something went wrong while creating or sending the PDF.")

if __name__ == "__main__":
    Bot.run()
