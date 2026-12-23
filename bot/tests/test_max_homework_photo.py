"""Regression tests for MAX direct homework photos. No real messages or models."""
import httpx
import pytest

from app import main, memory, max_client
from app.config import settings


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    memory._store = None
    monkeypatch.setattr(settings, "GROUP_MODE_ENABLED", False)
    monkeypatch.setattr(main.crm_ingest, "ingest_inbound", lambda *a, **kw: None)
    monkeypatch.setattr(main.crm_ingest, "ingest_outbound", lambda *a, **kw: None)
    yield
    memory._store = None


class FakeMax:
    def __init__(self, image):
        self.image = image
        self.downloads = []
        self.sent = []

    async def download_homework_image(self, url, limit):
        self.downloads.append((url, limit))
        return self.image

    async def send_message(self, user_id, text, buttons=None):
        self.sent.append((user_id, text))
        return True


def photo_update(text=None, url="https://i.oneme.ru/i?test=synthetic"):
    return {"update_type": "message_created", "message": {
        "sender": {"user_id": "501"},
        "recipient": {"chat_type": "dialog"},
        "body": {"mid": "synthetic", "text": text,
                 "attachments": [{"type": "image", "payload": {"url": url}}]},
    }}


@pytest.mark.asyncio
@pytest.mark.parametrize("note", [None, "", "Задание 3"])
async def test_max_photo_uses_existing_vision(monkeypatch, note):
    f = FakeMax((b"synthetic image", "image/png"))
    called = []

    async def explain(image, mime, caption):
        called.append((image, mime, caption))
        return "Подсказка для ребёнка"

    monkeypatch.setattr(main, "explain_homework_image", explain)
    await main._process_update(photo_update(note), "message_created", f)
    assert f.downloads == [("https://i.oneme.ru/i?test=synthetic", main.MAX_HOMEWORK_IMAGE_BYTES)]
    assert called == [(b"synthetic image", "image/png", note or "")]
    assert f.sent == [("501", "Подсказка для ребёнка")]
    assert memory.get_store().get("501").awaiting_homework is False


@pytest.mark.asyncio
async def test_max_missing_photo_still_replies_and_accepts_followup(monkeypatch):
    f = FakeMax(None)
    await main._process_update(photo_update(), "message_created", f)
    assert len(f.sent) == 1
    assert "напишите само задание" in f.sent[0][1]
    assert memory.get_store().get("501").awaiting_homework is True

    async def text_tutor(text):
        return "Текстовая подсказка"

    monkeypatch.setattr(main, "explain_homework_text", text_tutor)
    await main._process_update(
        {"message": {"sender": {"user_id": "501"},
                     "body": {"text": "I __ nine"}}},
        "message_created", f,
    )
    assert f.sent[-1] == ("501", "Текстовая подсказка")


@pytest.mark.asyncio
async def test_max_vision_error_not_silent(monkeypatch):
    f = FakeMax((b"synthetic", "image/png"))
    async def broken(*args):
        raise AttributeError("synthetic error")
    monkeypatch.setattr(main, "explain_homework_image", broken)
    await main._process_update(photo_update(), "message_created", f)
    assert len(f.sent) == 1 and "Не удалось" in f.sent[0][1]


@pytest.mark.asyncio
async def test_max_cdn_fetch_has_no_credentials_redirect_or_unbounded_body(monkeypatch):
    real = httpx.AsyncClient
    calls = []
    response = {"content": b"\x89PNG\r\n\x1a\nsynthetic", "mime": "image/png", "status": 200}

    def handler(request):
        calls.append(request)
        return httpx.Response(response["status"], headers={"content-type": response["mime"],
             **({"location": "https://127.0.0.1/secret"} if response["status"] == 302 else {})},
             stream=httpx.ByteStream(response["content"]))

    def factory(**kwargs):
        assert kwargs["follow_redirects"] is False
        return real(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(max_client.httpx, "AsyncClient", factory)
    client = max_client.MaxClient()
    client.token = "synthetic-token"
    assert await client.download_homework_image("https://i.oneme.ru/i?x=synthetic", 100) == (response["content"], "image/png")
    assert calls[0].headers.get("authorization") is None
    for invalid in ("http://i.oneme.ru/i", "https://127.0.0.1/secret",
                    "https://i.oneme.ru.evil.example/i", "https://i.oneme.ru@evil.example/i",
                    "https://i.oneme.ru:8443/i", "https://user@i.oneme.ru/i"):
        assert await client.download_homework_image(invalid, 100) is None
    assert len(calls) == 1
    assert await client.download_homework_image("https://i.oneme.ru/i", 4) is None
    response["status"] = 302
    assert await client.download_homework_image("https://i.oneme.ru/i", 100) is None
    assert len(calls) == 3
    response["status"] = 200
    response["mime"] = "text/html"
    assert await client.download_homework_image("https://i.oneme.ru/i", 100) is None
    response["mime"] = "image/png"
    response["content"] = b"not an image"
    assert await client.download_homework_image("https://i.oneme.ru/i", 100) is None

@pytest.mark.asyncio
async def test_group_photo_not_processed_in_private_mode(monkeypatch):
    f = FakeMax((b"synthetic", "image/png"))
    update = photo_update()
    update["message"]["recipient"] = {"chat_type": "chat", "chat_id": -100}
    await main._process_update(update, "message_created", f)
    assert f.downloads == [] and f.sent == []


@pytest.mark.asyncio
async def test_caption_non_homework_keeps_text_route(monkeypatch):
    f = FakeMax((b"synthetic", "image/png"))
    async def reply(*args, **kwargs):
        return "Ответ о стоимости"
    monkeypatch.setattr(main, "handle_message", reply)
    await main._process_update(photo_update("Сколько стоит обучение?"), "message_created", f)
    assert f.downloads == []
    assert f.sent == [("501", "Ответ о стоимости")]
