import unittest

from vigenere import (
    break_vigenere,
    break_vigenere_auto,
    normalize,
    vigenere_decrypt,
    vigenere_encrypt,
)


class TestVigenere(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("Clé à l'école"), "CLE A L'ECOLE")

    def test_vectors_enonce(self):
        self.assertEqual(vigenere_encrypt("ATTAQUE A L'AUBE", "CLE"), "CEXCBYG L P'CFFG")
        self.assertEqual(vigenere_decrypt("CEXCBYG L P'CFFG", "CLE"), "ATTAQUE A L'AUBE")
        self.assertEqual(vigenere_encrypt("LA CLE, 14H", "TP"), "EP VAX, 14W")
        self.assertEqual(vigenere_decrypt("EP VAX, 14W", "TP"), "LA CLE, 14H")

    def test_breaker_known_and_auto(self):
        sample = (
            "LE CHIFFREMENT DE VIGENERE EST UN SYSTEME DE CHIFFREMENT POLYALPHABETIQUE "
            "QUI UTILISE UNE CLE REPETEE POUR DECALER LES LETTRES DU MESSAGE CLAIR. "
            "EN FRANCAIS LA LETTRE E EST DE LOIN LA PLUS FREQUENTE DANS UN TEXTE LONG, "
            "CE QUI PERMET DE RETROUVER CHAQUE LETTRE DE LA CLE COLONNE PAR COLONNE."
        )
        cipher = vigenere_encrypt(sample, "RESEAU")
        self.assertEqual(break_vigenere(cipher, 6), "RESEAU")
        length, key, _, plain = break_vigenere_auto(cipher)
        self.assertEqual(length, 6)
        self.assertEqual(key, "RESEAU")
        self.assertEqual(plain, sample)


if __name__ == "__main__":
    unittest.main()
