import argparse
from collections import Counter
from pathlib import Path
import string
import sys

ALPHA = string.ascii_uppercase

# Frequences approximatives des lettres en francais (%)
FR_FREQ = {
    "A": 8.15, "B": 0.97, "C": 3.15, "D": 3.73, "E": 17.39, "F": 1.12,
    "G": 0.97, "H": 0.85, "I": 7.31, "J": 0.45, "K": 0.02, "L": 5.69,
    "M": 2.87, "N": 7.12, "O": 5.28, "P": 2.80, "Q": 1.21, "R": 6.64,
    "S": 8.14, "T": 7.22, "U": 6.38, "V": 1.64, "W": 0.03, "X": 0.41,
    "Y": 0.28, "Z": 0.15,
}


# --- Utilitaires ---

def normalize(text: str) -> str:
    """Passe en majuscules et retire les accents simples en gardant ponctuation et espaces."""
    table = str.maketrans("ÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ", "AAAEEEEIIOOUUUC")
    return text.upper().translate(table)


def letters_only(text: str) -> str:
    """Ne garde que les lettres A-Z apres normalisation."""
    return "".join(c for c in normalize(text) if c in ALPHA)


def check_key(key: str) -> str:
    k = letters_only(key)
    if not k:
        raise ValueError("la cle doit contenir au moins une lettre A-Z")
    return k


# --- Partie A : Module Vigenere ---

def vigenere_encrypt(text: str, key: str) -> str:
    """Chiffre un texte avec Vigenere (espaces, chiffres et ponctuation conserves)."""
    key = check_key(key)
    out = []
    idx = 0
    for ch in normalize(text):
        if ch in ALPHA:
            shift = ALPHA.index(key[idx % len(key)])
            out.append(ALPHA[(ALPHA.index(ch) + shift) % 26])
            idx += 1
        else:
            out.append(ch)
    return "".join(out)


def vigenere_decrypt(text: str, key: str) -> str:
    """Dechiffre un texte avec Vigenere (espaces, chiffres et ponctuation conserves)."""
    key = check_key(key)
    out = []
    idx = 0
    for ch in normalize(text):
        if ch in ALPHA:
            shift = ALPHA.index(key[idx % len(key)])
            out.append(ALPHA[(ALPHA.index(ch) - shift) % 26])
            idx += 1
        else:
            out.append(ch)
    return "".join(out)


# --- Partie B : Casseur de Vigenere ---

def break_vigenere(ciphertext: str, key_length: int) -> str:
    """Retrouve une cle de longueur L par analyse de frequence (lettre la plus frequente = E)."""
    if key_length < 1:
        raise ValueError("la longueur de cle L doit etre >= 1")
    letters = letters_only(ciphertext)
    if len(letters) < key_length:
        raise ValueError("texte trop court pour cette longueur de cle")

    key_chars = []
    for col in range(key_length):
        column = letters[col::key_length]
        most_common = Counter(column).most_common(1)[0][0]
        shift = (ALPHA.index(most_common) - ALPHA.index("E")) % 26
        key_chars.append(ALPHA[shift])

    return "".join(key_chars)


def french_chi2(text: str) -> float:
    """Mesure l'ecart aux frequences du francais (plus bas = texte plus naturel)."""
    letters = letters_only(text)
    n = len(letters)
    if n == 0:
        return float("inf")

    counts = Counter(letters)
    return sum(((counts[ch] - n * pct / 100.0) ** 2) / (n * pct / 100.0) for ch, pct in FR_FREQ.items())


def break_vigenere_auto(ciphertext: str, min_len: int = 2, max_len: int = 10):
    """Teste L de min_len a max_len et renvoie la meilleure (L, cle, score, texte)."""
    candidates = []
    for length in range(min_len, max_len + 1):
        key = break_vigenere(ciphertext, length)
        plain = vigenere_decrypt(ciphertext, key)
        score = french_chi2(plain)
        candidates.append((length, key, score, plain))

    # On prefere la plus petite longueur L dont le score est proche du minimum global
    # (evite de choisir un multiple 2*L quand L fonctionne deja).
    best_score = min(c[2] for c in candidates)
    for cand in candidates:
        if cand[2] <= best_score * 1.15:
            return cand
    return min(candidates, key=lambda c: c[2])


# --- Interface CLI ---

def _read_input(text: str, is_file: bool) -> str:
    if is_file:
        return Path(text).read_text(encoding="utf-8")
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description="CryptoBox - TP 2 : Vigenere et casseur")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_enc = sub.add_parser("enc", help="chiffrer avec Vigenere")
    p_enc.add_argument("text", help="message ou chemin de fichier avec --file")
    p_enc.add_argument("key", help="cle alphabetique")
    p_enc.add_argument("--file", action="store_true", help="lire le texte depuis un fichier")

    p_dec = sub.add_parser("dec", help="dechiffrer avec Vigenere")
    p_dec.add_argument("text", help="message chiffre ou chemin de fichier avec --file")
    p_dec.add_argument("key", help="cle alphabetique")
    p_dec.add_argument("--file", action="store_true", help="lire le texte depuis un fichier")

    p_brk = sub.add_parser("break", help="casser Vigenere avec une longueur de cle L connue")
    p_brk.add_argument("text", help="texte chiffre ou chemin de fichier avec --file")
    p_brk.add_argument("length", type=int, help="longueur de la cle L")
    p_brk.add_argument("--file", action="store_true", help="lire le texte depuis un fichier")

    p_auto = sub.add_parser("auto", help="casser Vigenere avec longueur inconnue (L=2..10)")
    p_auto.add_argument("text", help="texte chiffre ou chemin de fichier avec --file")
    p_auto.add_argument("--min-len", type=int, default=2)
    p_auto.add_argument("--max-len", type=int, default=10)
    p_auto.add_argument("--file", action="store_true", help="lire le texte depuis un fichier")

    args = parser.parse_args(argv)
    try:
        content = _read_input(args.text, args.file)
        if args.cmd == "enc":
            print(vigenere_encrypt(content, args.key))
        elif args.cmd == "dec":
            print(vigenere_decrypt(content, args.key))
        elif args.cmd == "break":
            key = break_vigenere(content, args.length)
            print(f"Cle trouvee (L={args.length}) : {key}")
            print(vigenere_decrypt(content, key))
        else:
            length, key, score, plain = break_vigenere_auto(content, args.min_len, args.max_len)
            print(f"Cle trouvee (L={length}, khi2={score:.1f}) : {key}")
            print(plain)
    except (ValueError, OSError) as e:
        sys.exit(f"Erreur : {e}")


if __name__ == "__main__":
    main()
