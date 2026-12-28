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
            "secretKey: {}",
            "password1: {}",
            '"passwordHash": "{}"',
            "secret_key {}",
            "密碼改成 {}",
            "密碼設為 {}",
            "密碼：「{}」",
            "AUTHORIZATION_HEADER={}",
            "authorization：{}",
            "authorization is {}",
            'Authorization: Digest username="u", response="{}"',
            "the new password, as agreed, will be {}",
            "{} 是密碼",
            "ssh user@host -p 22 , {}",
            "ssh -p 22 user@192.0.2.1 {}",
            "帳號 admin {}",
            "-----BEGIN OPENSSH PRIVATE KEY----- {} -----END OPENSSH PRIVATE KEY-----",
        )
        for secret in ("Xy7-fake-VALUE", "abcd1234", "basic-fake-1", "bearer2fake", "p@ss-9(x)", "onlyletters"):
            for template in formats:
                for before, after in (("", ""), ("login with ", " and then run more commands"), ("請用 ", " 然後繼續")):
                    text = before + template.format(secret) + after
                    with self.subTest(text=text):
                        self.assertNotIn(secret, mask(text))

    def test_normal_text_is_kept(self):
        for text in ("merge PR #42 after CI passes", "看 https://example.com/a/b 的說明", "fix the login page", "更新密碼的說明文件", "#42 的 token 用量"):
            with self.subTest(text=text):
                self.assertEqual(mask(text), text)

    def test_password_without_a_keyword(self):
        self.assertNotIn("Fake9value@", mask("帳號 100000001 Fake9value@ 從這裡登入"))


if __name__ == "__main__":
    unittest.main()
