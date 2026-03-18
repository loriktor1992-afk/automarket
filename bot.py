import asyncio
import html
import os
import tempfile
from pathlib import Path

import edge_tts
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

DEFAULT_VOICE = "ru-RU-SvetlanaNeural"
VOICE_PRESETS = {
    "svetlana": "ru-RU-SvetlanaNeural",
    "dmitry": "ru-RU-DmitryNeural",
}


async def synthesize_to_file(text: str, voice: str) -> Path:
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp_path = Path(tmp_file.name)
    tmp_file.close()

    communicator = edge_tts.Communicate(text=text, voice=voice)
    await communicator.save(str(tmp_path))
    return tmp_path


def parse_speak_args(raw: str) -> tuple[str, str]:
    if not raw:
        return DEFAULT_VOICE, ""

    chunks = raw.strip().split(maxsplit=1)
    first = chunks[0].lower()

    if first in VOICE_PRESETS:
        voice = VOICE_PRESETS[first]
        text = chunks[1] if len(chunks) > 1 else ""
        return voice, text

    return DEFAULT_VOICE, raw


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Я бесплатный TTS-бот на русском.\n\n"
        "Команды:\n"
        "/voices — доступные голоса\n"
        "/speak [svetlana|dmitry] <текст> — озвучить текст\n\n"
        "Также можно просто отправить текст, и я озвучу его голосом Svetlana."
    )


async def voices(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = "Доступные бесплатные голоса:\n"
    for key, value in VOICE_PRESETS.items():
        message += f"- {key}: <code>{html.escape(value)}</code>\n"
    await update.message.reply_text(message, parse_mode="HTML")


async def speak(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = " ".join(context.args).strip()
    voice, text = parse_speak_args(raw)

    if not text:
        await update.message.reply_text(
            "Использование: /speak [svetlana|dmitry] <текст>"
        )
        return

    await render_and_send_audio(update, text, voice)


async def speak_from_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (update.message.text or "").strip()
    if not text:
        return
    await render_and_send_audio(update, text, DEFAULT_VOICE)


async def render_and_send_audio(update: Update, text: str, voice: str) -> None:
    await update.message.chat.send_action(action=ChatAction.RECORD_VOICE)

    audio_path = None
    try:
        audio_path = await synthesize_to_file(text=text, voice=voice)
        with audio_path.open("rb") as audio:
            await update.message.reply_audio(
                audio=audio,
                title="Озвучка",
                performer=voice,
                caption=f"Голос: {voice}",
            )
    except Exception as exc:
        await update.message.reply_text(f"Не удалось озвучить текст: {exc}")
    finally:
        if audio_path and audio_path.exists():
            audio_path.unlink(missing_ok=True)


async def post_init(application: Application) -> None:
    me = await application.bot.get_me()
    print(f"Bot started: @{me.username}")


def main() -> None:
    load_dotenv()
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is not set. Add it to .env or environment variables."
        )

    app = Application.builder().token(token).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("voices", voices))
    app.add_handler(CommandHandler("speak", speak))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, speak_from_text))

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
