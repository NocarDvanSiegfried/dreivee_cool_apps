from unittest.mock import patch

from django.test import RequestFactory, SimpleTestCase, override_settings

from .wake_token import wake_token


@override_settings(ALLOWED_HOSTS=["localhost"], VOICE_RATE_LIMITS_ENABLED=False)
@patch.dict("os.environ", {"WAKE_LOCAL_DEMO": "1", "WAKE_JWT_SECRET": "x" * 32,
                           "DJANGO_PRODUCTION": "0", "DRIVEE_QA_MANUAL_VOICE": "0"})
class WakeTokenTests(SimpleTestCase):
    def request_token(self, origin, fetch_site="same-origin"):
        request = RequestFactory().post(
            "/api/voice/wake-token/",
            headers={"Host": "localhost", "Origin": origin, "Sec-Fetch-Site": fetch_site},
        )
        return wake_token(request)

    def test_local_next_proxy_can_request_a_token(self):
        self.assertEqual(self.request_token("http://localhost:3000").status_code, 200)

    def test_unlisted_origin_or_cross_origin_request_is_rejected(self):
        self.assertEqual(self.request_token("http://localhost:3001").status_code, 403)
        self.assertEqual(self.request_token("http://localhost:3000", "same-site").status_code, 403)
