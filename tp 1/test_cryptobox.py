import random
import string
import unittest

from cryptobox import *

KEY = "QWERTYUIOPASDFGHJKLZXCVBNM"


class Examples(unittest.TestCase):
    def test_caesar(self):
        self.assertEqual(caesar_encrypt("BONJOUR", 3), "ERQMRXU")
        self.assertEqual(caesar_decrypt("ERQMRXU", 3), "BONJOUR")
        self.assertIn((3, "BONJOUR"), caesar_brute("ERQMRXU"))
        self.assertEqual(len(caesar_brute("ABC")), 25)

    def test_subst(self):
        self.assertEqual(subst_encrypt("ATTAQUE", KEY), "QZZQJXT")
        self.assertEqual(subst_decrypt("QZZQJXT", KEY), "ATTAQUE")

    def test_trans(self):
        self.assertEqual(trans_encrypt("RENDEZVOUSAMIDI", "PORTE"), "ESIEVMRZANOIDUD")
        self.assertEqual(trans_decrypt("ESIEVMRZANOIDUD", "PORTE"), "RENDEZVOUSAMIDI")

    def test_roundtrip_random(self):
        rnd = random.Random(1)
        for _ in range(300):
            m = "".join(rnd.choice(string.ascii_uppercase) for _ in range(rnd.randint(1, 60)))
            kw = "".join(rnd.choice(string.ascii_uppercase) for _ in range(rnd.randint(1, 8)))
            sk = "".join(rnd.sample(string.ascii_uppercase, 26))
            k = rnd.randint(0, 25)
            self.assertEqual(caesar_decrypt(caesar_encrypt(m, k), k), m)
            self.assertEqual(subst_decrypt(subst_encrypt(m, sk), sk), m)
            padded = m + "X" * (-len(m) % len(kw))
            self.assertEqual(trans_decrypt(trans_encrypt(m, kw), kw), padded)

    def test_layers(self):
        m = "ATTAQUEZLEFORTAUXAUBE"
        for order in (["C", "S", "T"], ["T", "C", "S"], ["S", "T", "C"]):
            t = m
            for l in order:
                t = {"C": lambda x: caesar_encrypt(x, 7), "S": lambda x: subst_encrypt(x, KEY),
                     "T": lambda x: trans_encrypt(x, "PORTE")}[l](t)
            cands = dict(peel(t, order, KEY, "PORTE"))
            self.assertTrue(cands[7].startswith(m))


if __name__ == "__main__":
    unittest.main()
