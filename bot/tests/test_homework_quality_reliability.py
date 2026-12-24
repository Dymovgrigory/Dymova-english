"""Regression coverage for real tutor language and messenger reliability."""
import asyncio
import json
from unittest.mock import AsyncMock

import httpx
import pytest

from app import homework, llm, main, memory, max_client, telegram_client
from app.config import settings

TASK = "Write the sentence: I really like London.\n2. What about New York?"
HINT = "📘 Правило\nI really like London.\n\nПункт 1: сравни форму. Пункт 2: проверь."
QUESTION = "Почему надо делать одно и то же с обеими частями?"
RULE = "Пункт 1: убери прибавленное число. Пункт 2: убери вычтенное число."
FOLLOWUP = "Это сохраняет равенство обеих частей уравнения."

class FakeHTTP:
    def __init__(self, replies):
        self.replies=iter(replies)
        self.requests=[]
    async def post(self,url,headers=None,json=None,timeout=None):
        self.requests.append((url,json,timeout))
        return httpx.Response(200,json=next(self.replies),request=httpx.Request("POST",url))

@pytest.fixture
def providers(monkeypatch):
    monkeypatch.setattr(settings,"LLM_API_KEY","test-primary")
    monkeypatch.setattr(settings,"LLM_BASE_URL","https://primary.example/v1")
    monkeypatch.setattr(settings,"LLM_MODEL","primary-model")
    monkeypatch.setattr(settings,"LLM_ROLE_REASONING","reasoning-model")
    monkeypatch.setattr(settings,"LLM_FALLBACKS",json.dumps([{"base_url":"https://reserve.example/v1","api_key":"test-reserve","model":"reserve-model"}]))
    def install(*replies):
        c=FakeHTTP(replies)
        monkeypatch.setattr(llm,"_client",c)
        return c
    return install

def response(text,finish="stop"):
    return {"choices":[{"finish_reason":finish,"message":{"content":text}}]}

@pytest.mark.asyncio
async def test_tutor_does_not_erase_valid_english_words_or_newlines(providers):
    c=providers(response(HINT))
    answer=await homework.explain_homework_text(TASK)
    assert "I really like London." in answer
    assert "London.\n\nПункт 1" in answer
    assert c.requests[0][1]["messages"][1]["content"].find(TASK)>=0

@pytest.mark.asyncio
async def test_truncated_provider_answer_never_becomes_final_reply(providers):
    c=providers(response("Оборванный ответ","length"),response(HINT))
    answer=await homework.explain_homework_text(TASK)
    assert "I really like London." in answer
    assert len(c.requests)==2 and "reserve.example" in c.requests[1][0]

@pytest.mark.asyncio
async def test_reserve_has_reserved_time_budget(providers,monkeypatch):
    providers()
    monkeypatch.setattr(settings,"LLM_TOTAL_BUDGET_SEC",20)
    deadlines=[]
    async def provider(_client,p,*args,deadline=None,**kwargs):
        deadlines.append((p.base_url,deadline))
        return None if "primary" in p.base_url else "Готово"
    monkeypatch.setattr(llm,"_complete_with_provider",provider)
    assert await llm.get_llm().complete([{"role":"user","content":"Привет"}])=="Готово"
    assert len(deadlines)==2
    assert deadlines[1][1]-deadlines[0][1]>=4.0

def test_task_extraction_preserves_verbatim_task_and_short_exercise():
    assert homework._homework_task_text("Помоги с домашкой по английскому: "+TASK)==TASK
    assert homework._homework_task_text("ДЗ: 2+2?")=="2+2?"
    assert homework._homework_task_text("Помоги с домашкой, пожалуйста")==""

def test_expert_tutor_prompt_explains_why_and_checks_uncertainty():
    p=homework._homework_system_prompt().lower()
    for phrase in ("типичная ошибка","самопровер","не выдумывай","формул","уровень"):
        assert phrase in p
    assert "не давай готовых ответов" in p

@pytest.fixture
def fake_chat(monkeypatch):
    store=memory.MemoryStore(":memory:")
    monkeypatch.setattr(main,"get_store",lambda:store)
    monkeypatch.setattr(main.crm_ingest,"ingest_inbound",lambda *a,**kw:None)
    monkeypatch.setattr(main.crm_ingest,"ingest_outbound",lambda *a,**kw:None)
    monkeypatch.setattr(settings,"GROUP_MODE_ENABLED",False)
    monkeypatch.setattr(settings,"IDENTIFICATION_REQUIRED",False)
    monkeypatch.setattr(settings,"REGISTRATION_REQUIRED",False)
    monkeypatch.setattr(settings,"SLOW_NOTICE_SEC",0)
    monkeypatch.setattr(main,"_link_button_rows",lambda *a:[])
    monkeypatch.setattr(main,"_contextual_buttons",lambda *a:[])
    general=AsyncMock(return_value="GENERAL")
    monkeypatch.setattr(main,"handle_message",general)
    client=AsyncMock()
    client.send_message.return_value=True
    yield client,store,general
    store._conn.close()

async def send(client,channel,text,message_id):
    if channel=="telegram":
        await main._process_telegram_update({"update_id":message_id,"message":{
          "message_id":message_id,"chat":{"id":99001,"type":"private"},
          "from":{"id":99001,"first_name":"Synthetic"},"text":text}},client)
    else:
        await main._process_update({"message":{"sender":{"user_id":"99001"},
             "recipient":{"chat_type":"dialog"},"body":{"text":text}}},"message_created",client)

@pytest.mark.asyncio
@pytest.mark.parametrize("channel",["max","telegram"])
async def test_followup_waits_for_previous_homework_reply(fake_chat,monkeypatch,channel):
    client,store,general=fake_chat
    entered=asyncio.Event(); release=asyncio.Event()
    async def tutor(task):
        entered.set()
        await release.wait()
        return RULE
    monkeypatch.setattr(main,"explain_homework_text",tutor)
    follow=AsyncMock(return_value=FOLLOWUP)
    monkeypatch.setattr(main,"explain_homework_followup",follow)
    first=asyncio.create_task(send(client,channel,"ДЗ: 1. 3x + 7 = 22. 2. 4y - 3 = 25.",1))
    await asyncio.wait_for(entered.wait(),1)
    second=asyncio.create_task(send(client,channel,QUESTION,2))
    await asyncio.sleep(0.02)
    before=general.await_count
    release.set()
    await asyncio.wait_for(asyncio.gather(first,second),2)
    assert before==0
    assert [c.args[1] for c in client.send_message.await_args_list]==[RULE,FOLLOWUP]
    general.assert_not_awaited()

@pytest.mark.asyncio
async def test_reply_deadline_cancels_hung_generation():
    client=AsyncMock()
    finished=asyncio.Event()
    async def slow():
        try:
            await asyncio.sleep(999)
        finally:
            finished.set()
    with pytest.raises(asyncio.TimeoutError):
        await main._reply_while_alive(client,"synthetic",slow,timeout=0.01)
    assert finished.is_set()

@pytest.mark.asyncio
async def test_telegram_partial_long_delivery_is_not_reported_success(monkeypatch):
    c=telegram_client.TelegramClient()
    post=AsyncMock(side_effect=[({"message_id":1},None),(None,"synthetic delivery failure"),({"message_id":3},None)])
    monkeypatch.setattr(c,"_post_ext",post)
    ok,external,error=await c.send_message_ext("synthetic","я"*9000)
    assert not ok and external=="3" and error=="synthetic delivery failure"
    assert post.await_count==3

@pytest.mark.asyncio
async def test_max_splits_long_answer_and_attaches_buttons_only_last(monkeypatch):
    c=max_client.MaxClient()
    req=AsyncMock(side_effect=[({"message":{"id":"1"}},None),({"message":{"id":"2"}},None),({"message":{"id":"3"}},None)])
    monkeypatch.setattr(c,"_request_ext",req)
    ok,external,error=await c.send_message_ext("synthetic","я"*9000,buttons=[[{"type":"link","text":"Подробнее","url":"https://example.invalid"}]])
    assert ok and external=="3" and error is None
    payloads=[x.kwargs["json_body"] for x in req.await_args_list]
    assert len(payloads)==3 and "".join(x["text"] for x in payloads)=="я"*9000
    assert not any("attachments" in x for x in payloads[:-1])
    assert "attachments" in payloads[-1]

@pytest.mark.asyncio
async def test_telegram_http_200_error_is_not_delivery(monkeypatch):
    class Transport:
        def __init__(self,**kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self,*args): pass
        async def post(self,*args,**kwargs):
            return httpx.Response(200,json={"ok":False,"description":"synthetic rejection"})
    monkeypatch.setattr(settings,"TELEGRAM_BOT_TOKEN","synthetic-token")
    monkeypatch.setattr(telegram_client.httpx,"AsyncClient",Transport)
    ok,_,error=await telegram_client.TelegramClient().send_message_ext("synthetic","hello")
    assert not ok and error

@pytest.mark.asyncio
async def test_max_malformed_http_200_is_not_delivery(monkeypatch):
    class Transport:
        async def request(self,*args,**kwargs):
            return httpx.Response(200,json=["not","a","message"])
    monkeypatch.setattr(settings,"MAX_BOT_TOKEN","synthetic-token")
    monkeypatch.setattr(max_client,"_http",lambda:Transport())
    ok,_,error=await max_client.MaxClient().send_message_ext("synthetic","hello")
    assert not ok and error

@pytest.mark.asyncio
async def test_max_partial_delivery_returns_real_failure(monkeypatch):
    c=max_client.MaxClient()
    req=AsyncMock(side_effect=[({"message":{"id":"1"}},None),(None,"synthetic failure"),({"message":{"id":"3"}},None)])
    monkeypatch.setattr(c,"_request_ext",req)
    ok,external,error=await c.send_message_ext("synthetic","я"*9000)
    assert not ok and external=="3" and error=="synthetic failure"
    assert req.await_count==3

@pytest.mark.asyncio
async def test_primary_hang_leaves_time_for_reserve(providers,monkeypatch):
    providers()
    monkeypatch.setattr(settings,"LLM_TOTAL_BUDGET_SEC",2)
    class SlowPrimary:
        def __init__(self): self.reserve_timeout=None
        async def post(self,url,headers=None,json=None,timeout=None):
            if "primary.example" in url:
                await asyncio.sleep(5)
            self.reserve_timeout=timeout.read
            return httpx.Response(200,json=response(HINT),request=httpx.Request("POST",url))
    c=SlowPrimary()
    monkeypatch.setattr(llm,"_client",c)
    answer=await homework.explain_homework_text(TASK)
    assert "I really like London." in answer
    # Reserve receives its share rather than a deadline consumed by primary retries.
    assert c.reserve_timeout is not None and c.reserve_timeout>=0.4

@pytest.mark.asyncio
async def test_telegram_photo_failure_keeps_tutor_ready_for_corrected_text(fake_chat,monkeypatch):
    client,store,general=fake_chat
    client.download_file.return_value=None
    await main._process_telegram_update({"update_id":1,"message":{
        "message_id":1,"chat":{"id":99001,"type":"private"},
        "from":{"id":99001,"first_name":"Synthetic"},
        "photo":[{"file_id":"synthetic","file_size":100,"width":50}],"caption":"ДЗ"}},client)
    assert store.get("tg:99001",platform=main.TELEGRAM_PLATFORM).awaiting_homework
    tutor=AsyncMock(return_value=RULE)
    monkeypatch.setattr(main,"explain_homework_text",tutor)
    await send(client,"telegram","1. 3x + 7 = 22.",2)
    assert client.send_message.await_args.args[1]==RULE
    tutor.assert_awaited_once()
    general.assert_not_awaited()

@pytest.mark.asyncio
async def test_vision_cascade_budget_fits_reply_deadline(providers,monkeypatch):
    providers()
    monkeypatch.setattr(settings,"LLM_TOTAL_BUDGET_SEC",45)
    monkeypatch.setattr(settings,"REPLY_TIMEOUT_SEC",30)
    deadlines=[]
    async def provider(_client,p,*args,deadline=None,**kwargs):
        deadlines.append(deadline)
        return None if "primary" in p.base_url else HINT
    monkeypatch.setattr(llm,"_complete_with_provider",provider)
    started=asyncio.get_running_loop().time()
    assert await llm.get_llm().complete([{"role":"user","content":"Фото"}],raw=True,budget_scale=2)
    assert len(deadlines)==2 and deadlines[-1]-started<=28
    assert deadlines[-1]-deadlines[0]>=7
