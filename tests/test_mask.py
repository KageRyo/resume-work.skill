"""Run with: python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from find_sessions import mask  # noqa: E402

SECRET = "Xy7-fake-VALUE"


class MaskTest(unittest.TestCase):
    def test_secrets_are_hidden(self):
        for text in (
            f"pwd: {SECRET}",
            f"password={SECRET}",
            f"password {SECRET}",
            f"密碼是 {SECRET}",
            f"密碼：{SECRET}",
            f'{{"password": "{SECRET}"}}',
            f"{{'api_key': '{SECRET}'}}",
            f'password: "two words {SECRET}"',
            f'password: "cut off {SECRET}',
            f"DB_PASSWORD={SECRET}",
            f"API_KEY_PROD={SECRET}",
            f"Authorization: Bearer {SECRET}",
            f'"Authorization": "Basic {SECRET}"',
            f"curl -H 'authorization: bearer {SECRET}'",
            f"postgres://user:{SECRET}@host/db",
            f"redis://:{SECRET}@host",
            f"ghp_{SECRET}",
            f"sk-{SECRET}",
            f"-----BEGIN OPENSSH PRIVATE KEY----- {SECRET} -----END OPENSSH PRIVATE KEY-----",
        ):
            with self.subTest(text=text):
                self.assertNotIn(SECRET, mask(text))

    def test_normal_text_is_kept(self):
        for text in ("merge PR #42 after CI passes", "看 https://example.com/a/b 的說明", "fix the login page"):
            with self.subTest(text=text):
                self.assertEqual(mask(text), text)


if __name__ == "__main__":
    unittest.main()
