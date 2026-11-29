from unittest.mock import patch
from uuid import uuid4

from django.test import TestCase

from .demo_api import run_demo


class DemoRideTests(TestCase):
    def setUp(self):
        self.session = uuid4()
        self.revision = 0

    def turn(self, text):
        context = dict(session=self.session, revision=self.revision, request_id=uuid4())
        result = run_demo(context, transcript=text)
        self.revision = result["state"]["revision"]
        return result["state"]

    def test_recommendation_arrival_rating_and_explicit_second_order(self):
        self.turn("Какой заказ лучше?")
        self.assertEqual(self.turn("Бери его")["order"], "market")
        self.turn("Скажи пассажиру, что я на месте")
        self.assertEqual(self.turn("Отправь")["messages"][0]["text"],
                         "Здравствуйте! Я на месте. У главного входа в ТЦ «Туймаада».")
        self.turn("Я на месте")
        self.assertEqual(self.turn("Я на месте")["stage"], "waiting")
        self.assertEqual(self.turn("Начни поездку")["stage"], "trip")
        self.assertEqual(self.turn("Заверши поездку")["stage"], "completed")
        self.assertEqual(self.turn("Четыре звезды")["ratings"], {"market": 4})
        self.assertEqual(self.turn("Предложи Ивану 650")["price"], 650)
        self.turn("Я на месте")
        self.turn("Начинай поездку")
        self.turn("Заверши поездку")
        self.assertEqual(self.turn("Пропусти оценку")["ratings"], {"market": 4})

    def test_clarify_target_and_reject_stale_turn(self):
        self.assertEqual(self.turn("Прими заказ")["stage"], "offer")
        self.assertEqual(self.turn("У театра")["order"], "theatre")
        old = dict(session=self.session, revision=self.revision, request_id=uuid4())
        self.turn("Я на месте")
        stale = run_demo(old, transcript="Начни поездку")
        self.assertEqual(stale["state"]["stage"], "waiting")

    def test_tool_call_and_idempotent_confirmation(self):
        with patch("voice.demo_api.interpret", return_value=({"action": "accept", "order": "market"}, "")):
            self.turn("Возьми мне, пожалуйста, тот, где Анна")
        self.turn("Напиши пассажиру: Буду у входа")
        context = dict(session=self.session, revision=self.revision, request_id=uuid4())
        result = run_demo(context, transcript="Отправь")
        replay = run_demo(context, transcript="Отправь")
        self.assertEqual(result, replay)
        self.assertEqual(len(replay["state"]["messages"]), 1)
