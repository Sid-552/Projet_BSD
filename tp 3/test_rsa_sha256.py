import tempfile
import unittest
from pathlib import Path

from rsa_sha256 import (
    compare_files,
    crack_rsa,
    crack_sha256_4letters,
    rsa_decrypt_num,
    rsa_decrypt_word,
    rsa_encrypt_num,
    rsa_encrypt_word,
    rsa_keygen,
    sha256_file,
    sha256_text,
)


class TestRsaSha256(unittest.TestCase):
    def test_rsa_vectors_enonce(self):
        n, phi, d = rsa_keygen(5, 11, 3)
        self.assertEqual((n, phi, d), (55, 40, 27))
        self.assertEqual(rsa_encrypt_num(9, 3, n), 14)
        self.assertEqual(rsa_decrypt_num(14, d, n), 9)
        self.assertEqual(rsa_encrypt_word("BSD", 3, n), [1, 2, 27])
        self.assertEqual(rsa_decrypt_word([1, 2, 27], d, n), "BSD")

        n2, _, d2 = rsa_keygen(61, 53, 17)
        self.assertEqual((n2, d2), (3233, 2753))
        self.assertEqual(rsa_encrypt_num(65, 17, n2), 2790)
        self.assertEqual(rsa_decrypt_num(2790, d2, n2), 65)

    def test_crack_rsa(self):
        p, q, phi, d = crack_rsa(3233, 17)
        self.assertEqual(sorted([p, q]), [53, 61])
        self.assertEqual(phi, 3120)
        self.assertEqual(d, 2753)

    def test_sha256_vectors_enonce(self):
        self.assertEqual(
            sha256_text("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )
        self.assertEqual(
            sha256_text(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        )
        self.assertEqual(
            sha256_text("BSD"),
            "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93",
        )

    def test_sha256_files_and_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            f1 = Path(tmp) / "a.txt"
            f2 = Path(tmp) / "b.txt"
            f3 = Path(tmp) / "c.txt"
            f1.write_text("BSD", encoding="utf-8")
            f2.write_text("BSD", encoding="utf-8")
            f3.write_text("BSD!", encoding="utf-8")

            self.assertEqual(sha256_file(str(f1)), sha256_text("BSD"))
            self.assertTrue(compare_files(str(f1), str(f2))[0])
            self.assertFalse(compare_files(str(f1), str(f3))[0])

    def test_crack_sha256_4letters(self):
        h = sha256_text("TEST")
        self.assertEqual(crack_sha256_4letters(h), "TEST")


if __name__ == "__main__":
    unittest.main()
