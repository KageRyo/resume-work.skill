"""Run with: python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from find_sessions import mask  # noqa: E402


class MaskTest(unittest.TestCase):
    def test_secrets_are_hidden(self):
        formats = (
            "pwd: {}",
            "pwd:{}",
            "password={}",
            "password {}",
            "password is {}",
            "passwords: {}",
            "密碼{}",
            "密碼是{}",
            "密碼是 {}",
            "密碼：{}",
            "金鑰為{}",
            '{{"password": "{}"}}',
            "{{'api_key': '{}'}}",
            'password: "two words {}"',
            'password: "cut off {}',
            "DB_PASSWORD={}",
            "API_KEY_PROD={}",
            "access-key-id: {}",
            "token {}",
            "Authorization: Bearer {}",
            "Authorization: Token {}",
            "Authorization: {}",
            '"Authorization": "Basic {}"',
            "curl -H 'authorization: bearer {}'",
            "postgres://user:{}@host/db",
            "redis://:{}@host",
            "ghp_{}",
            "sk-{}",
            "-----BEGIN OPENSSH PRIVATE KEY----- {} -----END OPENSSH PRIVATE KEY-----",
        )
        for secret in ("Xy7-fake-VALUE", "abcd1234", "basic-fake-1", "bearer2fake"):
            for template in formats:
                for before, after in (("", ""), ("login with ", " and then run more commands"), ("請用 ", " 然後繼續")):
                    text = before + template.format(secret) + after
                    with self.subTest(text=text):
                        self.assertNotIn(secret, mask(text))

    def test_normal_text_is_kept(self):
        for text in ("merge PR #42 after CI passes", "看 https://example.com/a/b 的說明", "fix the login page", "更新密碼的說明文件"):
            with self.subTest(text=text):
                self.assertEqual(mask(text), text)


if __name__ == "__main__":
    unittest.main()
