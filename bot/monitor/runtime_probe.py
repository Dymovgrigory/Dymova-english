"""Exercise the deployed bot with synthetic updates and isolated state."""

import asyncio
import base64
import json
import logging
import re
import sys
import traceback
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch

from app import homework
from app.config import settings


def failure(component, detail, action):
    return {"component": component, "detail": detail, "action": action}


def reply_from(client):
    call = client.send_message.await_args
    return call.args[1] if call else ""


def issue_with_reply(reply, forbidden_answer):
    if not reply:
        return "Бот не отправил ответ на контрольное сообщение"
    if getattr(homework, "HOMEWORK_HINT_FALLBACK", None) == reply:
        return "Фокси не смог подтвердить качество подсказки и попросил уточнение"
    if reply == homework.HOMEWORK_TEXT_FALLBACK:
        return "Текстовая модель не вернула разбор задания"
    if re.search(forbidden_answer, reply, re.IGNORECASE):
        return "Ответ раскрыл решение или захватил соседнее упражнение"
    if not all(marker in reply.lower() for marker in ("пункт 1", "пункт 2")):
        return "В подсказке отсутствует разбор одного или обоих пунктов"
    return ""


async def max_photo(main, image):
    client = AsyncMock()
    client.download_homework_image.return_value = (image, "image/jpeg")
    client.send_message.return_value = True
    message = {
        "sender": {"user_id": 90123451},
        "body": {"text": "Объясни упражнение 3", "attachments": [
            {"type": "image", "payload": {"url": "https://example.invalid/task.png"}},
        ]},
    }
    await main._process_update({"message": message}, "message_created", client)
    return issue_with_reply(reply_from(client), r"\b(?:visited|went|umbrella)\b")


async def telegram_text(main):
    client = AsyncMock()
    client.send_message.return_value = True
    message = {
        "message_id": 1,
        "chat": {"id": 90123452, "type": "private"},
        "from": {"id": 90123452, "first_name": "Smoke"},
        "text": "ДЗ: Объясни, как решать уравнения. 1. 3x + 7 = 22. 2. 4y - 3 = 25.",
    }
    await main._process_telegram_update({"update_id": 1, "message": message}, client)
    answers = r"\b(?:x\s*=\s*5|y\s*=\s*7)\b"
    problem = issue_with_reply(reply_from(client), answers)
    if problem:
        return problem

    client.send_message.reset_mock()
    message["message_id"] = 2
    message["text"] = "Почему надо делать одно и то же с обеими частями?"
    await main._process_telegram_update({"update_id": 2, "message": message}, client)
    followup = reply_from(client)
    if re.search(answers, followup, re.IGNORECASE):
        return "Фокси выдал готовый ответ на уточняющий вопрос"
    if not re.search(r"равенств|уравнен|обе(?:ими|их)\s+(?:част|сторон)", followup, re.IGNORECASE):
        return "Ответ на уточняющий вопрос потерял контекст задания"
    return ""


async def collect(main, image):
    problems = []
    probes = (
        ("Домашка в MAX", lambda: max_photo(main, image), "Проверьте разбор фото и модель для изображений."),
        ("Домашка в Telegram", lambda: telegram_text(main), "Проверьте текстовую модель и проверку подсказок."),
    )
    for name, probe, action in probes:
        try:
            detail = await asyncio.wait_for(probe(), timeout=75)
            if detail:
                problems.append(failure(name, detail, action))
        except Exception as exc:
            frames = traceback.extract_tb(exc.__traceback__)
            location = f"{frames[-1].name}:{frames[-1].lineno}" if frames else "unknown"
            problems.append(failure(name, f"Контрольный сценарий прервался ({type(exc).__name__}, {location})", action))
    return problems


def run():
    logging.disable(logging.CRITICAL)
    image = base64.b64decode(sys.argv[1], validate=True)
    with TemporaryDirectory() as directory:
        work = Path(directory)
        settings.DB_PATH = str(work / "smoke.sqlite")
        settings.STATE_FILE = ""
        settings.CONV_LOG_FILE = str(work / "conversations.jsonl")
        settings.IDENTIFICATION_REQUIRED = False
        settings.REGISTRATION_REQUIRED = False
        homework.HOMEWORK_IMAGE_DIR = str(work / "homework")
        from app import main

        with patch("app.crm_ingest.ingest_inbound", return_value=None), \
             patch("app.crm_ingest.ingest_outbound"), \
             patch("app.main.handle_message", new=AsyncMock(return_value="")):
            print(json.dumps(asyncio.run(collect(main, image)), ensure_ascii=False))


if __name__ == "__main__":
    run()
