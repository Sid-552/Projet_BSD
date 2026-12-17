import argparse
import hashlib
import itertools
from pathlib import Path
import string
import sys

ALPHA = string.ascii_uppercase


# --- Partie A : RSA jouet (sans bibliotheque RSA ni pow(m, e, n)) ---

def puissance_mod(base: int, exp: int, mod: int) -> int:
    """Calcule (base ** exp) mod mod manuellement par multiplications successives."""
    if exp < 0 or mod <= 0:
        raise ValueError("exp doit etre >= 0 et mod > 0")
    r = 1 % mod
    b = base % mod
    for _ in range(exp):
        r = (r * b) % mod
    return r


def check_e(e: int, phi: int) -> None:
    """Verifie qu'aucun entier de 2 a e ne divise a la fois e et phi."""
    if e <= 1 or e >= phi:
        raise ValueError("e doit verifier 1 < e < phi")
    for d in range(2, e + 1):
        if e % d == 0 and phi % d == 0:
            raise ValueError(f"e={e} n'est pas premier avec phi={phi} (diviseur commun : {d})")


def find_d(e: int, phi: int) -> int:
    """Trouve d tel que (e * d) mod phi == 1 par recherche lineaire."""
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d
    raise ValueError("aucun inverse modulaire d trouve")


def rsa_keygen(p: int, q: int, e: int):
    """Genere (n, phi, d) a partir de p, q et e."""
    n = p * q
    phi = (p - 1) * (q - 1)
    check_e(e, phi)
    d = find_d(e, phi)
    return n, phi, d


def rsa_encrypt_num(m: int, e: int, n: int) -> int:
    if not (0 <= m < n):
        raise ValueError(f"entier m={m} hors bornes [0, {n - 1}]")
    return puissance_mod(m, e, n)


def rsa_decrypt_num(c: int, d: int, n: int) -> int:
    if not (0 <= c < n):
        raise ValueError(f"chiffre c={c} hors bornes [0, {n - 1}]")
    return puissance_mod(c, d, n)


def rsa_encrypt_word(word: str, e: int, n: int):
    """Chiffre chaque lettre A=0..Z=25 separement (necessite n > 25)."""
    if n <= 25:
        raise ValueError("n doit etre strictement superieur a 25 pour chiffrer des lettres")
    clean = "".join(c for c in word.upper() if c in ALPHA)
    return [rsa_encrypt_num(ALPHA.index(c), e, n) for c in clean]


def rsa_decrypt_word(numbers, d: int, n: int) -> str:
    """Dechiffre une liste d'entiers en lettres A=0..Z=25."""
    chars = []
    for c in numbers:
        m = rsa_decrypt_num(int(c), d, n)
        if not (0 <= m < 26):
            raise ValueError(f"valeur dechiffree {m} hors plage A-Z (0..25)")
        chars.append(ALPHA[m])
    return "".join(chars)


def factor_n(n: int):
    """Factorise un petit entier n en (p, q) en testant 2, 3, 4..."""
    for div in range(2, int(n ** 0.5) + 1):
        if n % div == 0:
            return div, n // div
    raise ValueError(f"impossible de factoriser n={n}")


def crack_rsa(n: int, e: int):
    """Retrouve (p, q, phi, d) a partir de la cle publique (n, e)."""
    p, q = factor_n(n)
    phi = (p - 1) * (q - 1)
    d = find_d(e, phi)
    return p, q, phi, d


# --- Partie B : Empreintes SHA-256 ---

def sha256_text(text: str) -> str:
    """Calcule l'empreinte SHA-256 (hexadecimal) d'une chaine UTF-8."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: str) -> str:
    """Calcule l'empreinte SHA-256 d'un fichier par blocs."""
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compare_files(path1: str, path2: str):
    """Compare deux fichiers via leur empreinte SHA-256."""
    h1 = sha256_file(path1)
    h2 = sha256_file(path2)
    return h1 == h2, h1, h2


def crack_sha256_4letters(target_hash: str) -> str:
    """Recherche par force brute un mot de passe de 4 lettres majuscules (AAAA..ZZZZ)."""
    target = target_hash.strip().lower()
    for combo in itertools.product(ALPHA, repeat=4):
        word = "".join(combo)
        if hashlib.sha256(word.encode("utf-8")).hexdigest() == target:
            return word
    return None


# --- Interface CLI ---

def main(argv=None):
    parser = argparse.ArgumentParser(description="CryptoBox - TP 3 : RSA jouet et SHA-256")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_kg = sub.add_parser("keygen", help="generer (n, phi, d) a partir de p, q, e")
    p_kg.add_argument("p", type=int)
    p_kg.add_argument("q", type=int)
    p_kg.add_argument("e", type=int)

    p_en = sub.add_parser("enc-num", help="chiffrer un entier m avec (e, n)")
    p_en.add_argument("m", type=int)
    p_en.add_argument("e", type=int)
    p_en.add_argument("n", type=int)

    p_dn = sub.add_parser("dec-num", help="dechiffrer un entier c avec (d, n)")
    p_dn.add_argument("c", type=int)
    p_dn.add_argument("d", type=int)
    p_dn.add_argument("n", type=int)

    p_ew = sub.add_parser("enc-word", help="chiffrer un mot A-Z avec (e, n)")
    p_ew.add_argument("word")
    p_ew.add_argument("e", type=int)
    p_ew.add_argument("n", type=int)

    p_dw = sub.add_parser("dec-word", help="dechiffrer des entiers en mot avec (d, n)")
    p_dw.add_argument("d", type=int)
    p_dw.add_argument("n", type=int)
    p_dw.add_argument("numbers", nargs="+", type=int)

    p_cr = sub.add_parser("crack-rsa", help="factoriser n et dechiffrer avec (n, e)")
    p_cr.add_argument("n", type=int)
    p_cr.add_argument("e", type=int)
    p_cr.add_argument("numbers", nargs="*", type=int)

    p_ht = sub.add_parser("hash-text", help="SHA-256 d'un texte")
    p_ht.add_argument("text")

    p_hf = sub.add_parser("hash-file", help="SHA-256 d'un fichier")
    p_hf.add_argument("path")

    p_cf = sub.add_parser("compare", help="comparer deux fichiers par SHA-256")
    p_cf.add_argument("file1")
    p_cf.add_argument("file2")

    p_bf = sub.add_parser("crack-hash", help="force brute SHA-256 sur 4 lettres majuscules")
    p_bf.add_argument("target_hash")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "keygen":
            n, phi, d = rsa_keygen(args.p, args.q, args.e)
            print(f"n={n}  phi={phi}  d={d}")
        elif args.cmd == "enc-num":
            print(rsa_encrypt_num(args.m, args.e, args.n))
        elif args.cmd == "dec-num":
            print(rsa_decrypt_num(args.c, args.d, args.n))
        elif args.cmd == "enc-word":
            print(" ".join(str(x) for x in rsa_encrypt_word(args.word, args.e, args.n)))
        elif args.cmd == "dec-word":
            print(rsa_decrypt_word(args.numbers, args.d, args.n))
        elif args.cmd == "crack-rsa":
            p, q, phi, d = crack_rsa(args.n, args.e)
            print(f"p={p}  q={q}  phi={phi}  d={d}")
            if args.numbers:
                print(rsa_decrypt_word(args.numbers, d, args.n))
        elif args.cmd == "hash-text":
            print(sha256_text(args.text))
        elif args.cmd == "hash-file":
            print(sha256_file(args.path))
        elif args.cmd == "compare":
            same, h1, h2 = compare_files(args.file1, args.file2)
            print(f"Fichier 1 : {h1}")
            print(f"Fichier 2 : {h2}")
            print("IDENTIQUES" if same else "MODIFIES")
        elif args.cmd == "crack-hash":
            pwd = crack_sha256_4letters(args.target_hash)
            print(pwd if pwd is not None else "Aucun mot de passe trouve")
    except (ValueError, OSError) as e:
        sys.exit(f"Erreur : {e}")


if __name__ == "__main__":
    main()
