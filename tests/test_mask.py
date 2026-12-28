"""Run with: python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from find_sessions import mask  # noqa: E402

NEAR_KEYWORD = (
    "pwd:{}", "password={}", "password {}", "password is {}", "password1: {}", "密碼{}", "密碼是{}", "密碼：「{}」",
    "密碼改成 {}", "金鑰為{}", '{{"password": "{}"}}', "{{'api_key': '{}'}}", "secretKey: {}", "DB_PASS={}",
    "dbPass={}", '"pass": "{}"', "pass：{}", "API_KEY_PROD={}", "Authorization: Token {}", "AUTHORIZATION_HEADER={}",
    'Authorization: Digest username="u", response="{}"', "{} 是密碼", "{} 是我的密碼", "{} is the database password",
    "ssh user@host -p 22 , {}", "ssh -p 22 user@192.0.2.1 {}", "ssh 密碼 {} root@host", "帳號 admin {}",
)
BY_SHAPE = (
    ("Bearer {}", "abcdefgh12"), ("postgres://user:{}@host/db", "abc"), ("redis://:{}@host", "p@ss/w"),
    ("ghp_{}", "abcdefgh1234"), ("sk-{}", "abcdefgh1234"), ("-----BEGIN OPENSSH PRIVATE KEY----- {}", "abc"),
    ("100000001 {}", "Fake9value@"), ("100000001 {}", "aB3/xY+9kLm="), ("100000001 {}", "Fake/9value!"),
)
AROUND = (("", ""), ("login with ", " and then run more"), ("請用 ", " 然後繼續"))


class MaskTest(unittest.TestCase):
    def check(self, template, secret):
        for before, after in AROUND:
            text = before + template.format(secret) + after
            with self.subTest(text=text):
                self.assertNotIn(secret, mask(text))

    def test_prompts_with_a_keyword(self):
        for secret in ("Xy7-fake-VALUE", "correcthorse", "zq7", "１２３４５６", "zq 12 cd", "開門暗號"):
            for template in NEAR_KEYWORD:
                self.check(template, secret)

    def test_secrets_with_a_known_shape(self):
        for template, secret in BY_SHAPE:
            self.check(template, secret)

    def test_normal_text_is_kept(self):
        for text in (
            "merge PR #42 after CI passes",
            "看 https://example.com/a/b 的說明",
            "see @~/notes/v2/plan.md and ./a1/b=2.txt",
        ):
            with self.subTest(text=text):
                self.assertEqual(mask(text), text)


if __name__ == "__main__":
    unittest.main()
