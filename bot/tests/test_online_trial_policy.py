"""The approved first free online trial is a manager-mediated request.
No invoice, booking, notification, CRM record or external request in these tests.
"""
import asyncio
import json
import unittest
from unittest.mock import AsyncMock, patch

from fastapi.responses import JSONResponse
from app.config import settings
from app.platform import public_api as api


def group(caption):
    return {"id": 1, "caption": caption, "filial_id": 10,
            "filial_caption": "Фоксинбург Лихачевский", "free_slots": 3}


def request(kind="trial"):
    return api.BookingRequest(
        parent_name="Тест", phone="+70000000000", child_name="Макет",
        group_id=1, lesson_id=55, kind=kind, source="online",
    )


class TestOnlineTrialPolicy(unittest.TestCase):
    def test_authoritative_labels_only(self):
        for s in ("Online My Level 1", "Онлайн Get Involved B1", "My Level — онлайн"):
            self.assertTrue(api._online_trial_request(group(s), {}))
        self.assertTrue(api._online_trial_request(group("My Level 1"), {"title":"Онлайн My Level 1"}))
        self.assertFalse(api._online_trial_request(group("Get Involved A1+"), {}))
        self.assertFalse(api._online_trial_request(group("Онлайн открытый урок"), {"for_events":True}))

    def test_schedule_does_not_quote_old_online_price(self):
        with patch.object(settings, "TRIAL_PAID", True), patch.object(api.booking,"group_teacher",return_value=""):
            for duration in (40,60):
                online=api._group_card(group("Онлайн My Level 1"),duration)
                self.assertTrue(online["online_trial_request"])
                self.assertIsNone(online["trial_price_rub"])
            offline=api._group_card(group("Get Involved A1+"),60)
            self.assertFalse(offline["online_trial_request"])
            self.assertEqual(offline["trial_price_rub"], settings.TRIAL_PRICE_60_RUB)
            event=api._group_card(group("Онлайн мероприятие"),60,meta={"for_events":True,"cost_per_event":500})
            self.assertFalse(event["online_trial_request"])
            self.assertEqual(event["event_price_rub"],500)

    def test_online_trial_never_books_or_pays(self):
        for paid in (True,False):
            with patch.object(settings,"TRIAL_PAID",paid), \
                 patch.object(api.bb_store,"get_group",return_value=group("Online My Level 1")), \
                 patch.object(api.bb_store,"group_meta_map",return_value={}), \
                 patch.object(api,"_create_paid_booking",new_callable=AsyncMock) as pay, \
                 patch.object(api,"_create_free_booking",new_callable=AsyncMock) as book, \
                 patch.object(api.analytics,"track") as track:
                r=asyncio.run(api.create_booking(request(),None))
                self.assertEqual(r.status_code,422)
                info=json.loads(r.body)
                self.assertEqual(info["status"],"online_trial_request")
                self.assertEqual(info["request_url"],"https://dymova-english.ru/online-zanyatiya")
                self.assertFalse(info["ok"])
                pay.assert_not_awaited()
                book.assert_not_awaited()
                track.assert_not_called()

    def test_offline_enrollment_and_event_paths_unchanged(self):
        for caption,kind,meta in (
            ("Get Involved A1+","trial",{}),
            ("Online Get Involved B1","enroll",{}),
            ("Онлайн мероприятие","trial",{1:{"for_events":True}}),
        ):
            with patch.object(settings,"TRIAL_PAID",True), \
                 patch.object(api.bb_store,"get_group",return_value=group(caption)), \
                 patch.object(api.bb_store,"group_meta_map",return_value=meta), \
                 patch.object(api,"_create_paid_booking",new_callable=AsyncMock,
                              return_value=JSONResponse({"ok":True},status_code=201)) as pay, \
                 patch.object(api,"_create_free_booking",new_callable=AsyncMock) as book, \
                 patch.object(api.analytics,"track"):
                req=request(kind)
                # Client saying "online" in source is not authority to waive offline payments.
                r=asyncio.run(api.create_booking(req,None))
                self.assertEqual(r.status_code,201)
                pay.assert_awaited_once_with(req)
                book.assert_not_awaited()
