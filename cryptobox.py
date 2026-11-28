import argparse
import string
import sys

ALPHA = string.ascii_uppercase


# utilitaires
def clean(text: str) -> str:
    """Majuscules A-Z uniquement (retire espaces, accents simples, ponctuation)."""
    table = str.maketrans("ÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ", "AAAEEEEIIOOUUUC")
    text = text.upper().translate(table)
    return "".join(c for c in text if c in ALPHA)


def check_text(text: str) -> str:
    t = clean(text)
    if not t:
        raise ValueError("message vide ou sans lettres A-Z")
    return t


def check_subst_key(key: str) -> str:
    k = key.upper()
    if len(k) != 26 or set(k) != set(ALPHA):
        raise ValueError("la cle de substitution doit contenir les 26 lettres, une fois chacune")
    return k


def check_word(word: str) -> str:
    w = clean(word)
    if not w:
        raise ValueError("mot-cle vide")
    return w


# Cesar
def caesar_encrypt(text: str, k: int) -> str:
    return "".join(ALPHA[(ALPHA.index(c) + k) % 26] for c in check_text(text))


def caesar_decrypt(text: str, k: int) -> str:
    return caesar_encrypt(text, -k)


def caesar_brute(text: str):
    """Teste les 25 cles (1 a 25). Renvoie [(k, clair)]."""
    return [(k, caesar_decrypt(text, k)) for k in range(1, 26)]


# Substitution
def subst_encrypt(text: str, key: str) -> str:
    key = check_subst_key(key)
    return "".join(key[ALPHA.index(c)] for c in check_text(text))


def subst_decrypt(text: str, key: str) -> str:
    key = check_subst_key(key)
    return "".join(ALPHA[key.index(c)] for c in check_text(text))


# Transposition
def _column_order(keyword: str):
    """Indices de colonnes dans l'ordre alphabetique des lettres du mot-cle.
    Lettres repetees : departage de gauche a droite."""
    return sorted(range(len(keyword)), key=lambda i: (keyword[i], i))


def trans_encrypt(text: str, keyword: str) -> str:
    text, kw = check_text(text), check_word(keyword)
    n = len(kw)
    text += "X" * (-len(text) % n)
    rows = [text[i:i + n] for i in range(0, len(text), n)]
    return "".join("".join(r[c] for r in rows) for c in _column_order(kw))


def trans_decrypt(text: str, keyword: str) -> str:
    text, kw = check_text(text), check_word(keyword)
    n = len(kw)
    if len(text) % n:
        raise ValueError(f"longueur {len(text)} non multiple de {n} (taille du mot-cle)")
    h = len(text) // n
    cols = {}
    for pos, c in enumerate(_column_order(kw)):
        cols[c] = text[pos * h:(pos + 1) * h]
    return "".join(cols[c][r] for r in range(h) for c in range(n))


# Couches
def remove_layer(text: str, layer: str, subst_key=None, trans_key=None, k=None) -> str:
    if layer == "C":
        return caesar_decrypt(text, k)
    if layer == "S":
        return subst_decrypt(text, subst_key)
    if layer == "T":
        return trans_decrypt(text, trans_key)
    raise ValueError(f"couche inconnue : {layer}")


def peel(text: str, order, subst_key, trans_key):
    """order = ordre de CHIFFREMENT (ex. ['C','S','T']). On retire en sens inverse.
    Si C est present, renvoie les 25 candidats [(k, clair)]."""
    order = [o.strip().upper() for o in order]
    results = []
    for k in range(1, 26) if "C" in order else [None]:
        t = text
        for layer in reversed(order):
            t = remove_layer(t, layer, subst_key, trans_key, k)
        results.append((k, t))
    return results


# Interface
def main(argv=None):
    p = argparse.ArgumentParser(description="CryptoBox - brique 1")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("caesar", help="chiffre de Cesar")
    c.add_argument("mode", choices=["enc", "dec", "brute"])
    c.add_argument("text")
    c.add_argument("key", nargs="?", type=int)

    s = sub.add_parser("subst", help="substitution (cle de 26 lettres)")
    s.add_argument("mode", choices=["enc", "dec"])
    s.add_argument("text")
    s.add_argument("key")

    t = sub.add_parser("trans", help="transposition par colonnes (mot-cle)")
    t.add_argument("mode", choices=["enc", "dec"])
    t.add_argument("text")
    t.add_argument("key")

    l = sub.add_parser("layers", help="retire 3 couches (challenge)")
    l.add_argument("text")
    l.add_argument("--order", required=True, help="ordre de CHIFFREMENT, ex. C,S,T")
    l.add_argument("--subst-key")
    l.add_argument("--trans-key")

    a = p.parse_args(argv)
    try:
        if a.cmd == "caesar":
            if a.mode == "brute":
                for k, m in caesar_brute(a.text):
                    print(f"k={k:2d}  {m}")
            else:
                if a.key is None:
                    p.error("la cle k est requise pour enc/dec")
                f = caesar_encrypt if a.mode == "enc" else caesar_decrypt
                print(f(a.text, a.key))
        elif a.cmd == "subst":
            print((subst_encrypt if a.mode == "enc" else subst_decrypt)(a.text, a.key))
        elif a.cmd == "trans":
            print((trans_encrypt if a.mode == "enc" else trans_decrypt)(a.text, a.key))
        else:
            for k, m in peel(clean(a.text), a.order.split(","), a.subst_key, a.trans_key):
                print(m if k is None else f"k={k:2d}  {m}")
    except ValueError as e:
        sys.exit(f"Erreur : {e}")


if __name__ == "__main__":
    main()
