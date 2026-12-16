import argparse
from pathlib import Path
import string
import sys

import cv2

ALPHA = string.ascii_uppercase
BASE_DIR = Path(__file__).resolve().parent
PRINTS_DIR = BASE_DIR / "empreintes"
MESSAGE_PATH = BASE_DIR / "sujet" / "message.txt"
THRESHOLD = 0.60

# Frequences approximatives des lettres en francais (%)
FR_FREQ = {
    "A": 8.15, "B": 0.97, "C": 3.15, "D": 3.73, "E": 17.39, "F": 1.12,
    "G": 0.97, "H": 0.85, "I": 7.31, "J": 0.45, "K": 0.02, "L": 5.69,
    "M": 2.87, "N": 7.12, "O": 5.28, "P": 2.80, "Q": 1.21, "R": 6.64,
    "S": 8.14, "T": 7.22, "U": 6.38, "V": 1.64, "W": 0.03, "X": 0.41,
    "Y": 0.28, "Z": 0.15,
}


# --- Outils texte & Vigenere ---

def normalize(text: str) -> str:
    """Passe en majuscules et retire les accents courants."""
    accents = str.maketrans("ÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ", "AAAEEEEIIOOUUUC")
    return text.upper().translate(accents)


def vigenere_decrypt(text: str, key: str) -> str:
    """Dechiffre un texte avec Vigenere en gardant espaces et ponctuation."""
    key = "".join(c for c in normalize(key) if c in ALPHA)
    out = []
    idx = 0
    for ch in normalize(text):
        if ch in ALPHA:
            shift = ord(key[idx % len(key)]) - ord("A")
            plain = chr((ord(ch) - ord("A") - shift) % 26 + ord("A"))
            out.append(plain)
            idx += 1
        else:
            out.append(ch)
    return "".join(out)


def french_chi2(text: str) -> float:
    """Score du khi-deux par rapport aux frequences du francais (plus bas = mieux)."""
    letters = [c for c in normalize(text) if c in ALPHA]
    total = len(letters)
    if total == 0:
        return float("inf")

    score = 0.0
    for ch, pct in FR_FREQ.items():
        expected = total * pct / 100.0
        observed = letters.count(ch)
        score += (observed - expected) ** 2 / expected
    return score


# --- Traitement d'empreintes ---

def load_gray(filename: str):
    path = PRINTS_DIR / filename
    img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        sys.exit(f"Erreur : image introuvable ({path})")
    return img


def compare_prints(trace, suspect):
    """Compare une trace a une empreinte par rotation + template matching."""
    small_trace = cv2.resize(trace, None, fx=0.5, fy=0.5)
    small_ref = cv2.resize(suspect, None, fx=0.5, fy=0.5)
    h, w = small_trace.shape

    best_score = -1.0
    best_angle = 0
    best_pos = (0, 0)

    for angle in range(-60, 61, 3):
        mat = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        rotated = cv2.warpAffine(small_trace, mat, (w, h), borderMode=cv2.BORDER_REPLICATE)
        center = rotated[h // 4 : 3 * h // 4, w // 4 : 3 * w // 4]

        result = cv2.matchTemplate(small_ref, center, cv2.TM_CCOEFF_NORMED)
        _, score, _, pos = cv2.minMaxLoc(result)

        if score > best_score:
            best_score = score
            best_angle = angle
            best_pos = pos

    return best_score, best_angle, best_pos


def list_suspects():
    files = sorted(p.name for p in PRINTS_DIR.glob("team*.png"))
    if not files:
        sys.exit(f"Erreur : aucune empreinte team*.png dans {PRINTS_DIR}")
    return files


def extract_key(filename: str) -> str:
    # Format attendu : teamXX_CLE.png
    return Path(filename).stem.split("_")[1]


def read_message() -> str:
    if not MESSAGE_PATH.exists():
        sys.exit(f"Erreur : message introuvable ({MESSAGE_PATH})")
    return MESSAGE_PATH.read_text(encoding="utf-8")


# --- Commandes ---

def run_investigation():
    trace = load_gray("trace.png")
    results = []

    for name in list_suspects():
        score, _, _ = compare_prints(trace, load_gray(name))
        results.append((score, name))

    results.sort(reverse=True)

    print(f"Seuil : {THRESHOLD}")
    for score, name in results:
        tag = "  <-- COUPABLE" if score > THRESHOLD else ""
        print(f"{name:22} {score:.3f}{tag}")
    print()

    best_score, best_name = results[0]
    if best_score <= THRESHOLD:
        print("Aucun score au-dessus du seuil : reponse INCONNU")
        return

    key = extract_key(best_name)
    print(f"Coupable : {best_name} (cle : {key})")
    print(vigenere_decrypt(read_message(), key))


def annotate_print(filename: str):
    trace = load_gray("trace.png")
    suspect = load_gray(filename)
    score, angle, (x, y) = compare_prints(trace, suspect)

    box_size = trace.shape[0] // 2
    img = cv2.cvtColor(suspect, cv2.COLOR_GRAY2BGR)
    cv2.rectangle(img, (2 * x, 2 * y), (2 * x + box_size, 2 * y + box_size), (0, 0, 255), 3)
    cv2.putText(
        img,
        f"score={score:.3f} angle={angle}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 0, 255),
        2,
    )

    out_path = PRINTS_DIR / f"annote_{filename}"
    cv2.imwrite(str(out_path), img)
    print(f"Image enregistree : {out_path}")


def crack_message(text: str, crib: str = "LECODEEST"):
    """Retrouve la cle Vigenere en faisant glisser un mot probable (crib)."""
    letters = [c for c in normalize(text) if c in ALPHA]
    best_chi2 = float("inf")
    best_key = None

    for pos in range(len(letters) - len(crib) + 1):
        shifts = [(ord(letters[pos + i]) - ord(crib[i])) % 26 for i in range(len(crib))]

        for key_len in range(2, len(crib)):
            # Verifie si les decalages se repetent avec une periode key_len
            is_periodic = all(shifts[i] == shifts[i % key_len] for i in range(len(crib)))
            if not is_periodic:
                continue

            key = "".join(ALPHA[shifts[(i - pos) % key_len]] for i in range(key_len))
            chi2 = french_chi2(vigenere_decrypt(text, key))
            if chi2 < best_chi2:
                best_chi2 = chi2
                best_key = key

    return best_key


def main(argv=None):
    parser = argparse.ArgumentParser(description="TP2 - Enquete empreintes et Vigenere")
    sub = parser.add_subparsers(dest="cmd")

    p_ann = sub.add_parser("annoter", help="encadre la zone trouvee sur une empreinte")
    p_ann.add_argument("image", help="nom du fichier (ex: team15_MUSCADE.png)")

    sub.add_parser("casser", help="retrouve la cle sans empreinte via un crib")

    args = parser.parse_args(argv)

    if args.cmd == "annoter":
        annotate_print(args.image)
    elif args.cmd == "casser":
        msg = read_message()
        key = crack_message(msg)
        if key is None:
            sys.exit("Aucune cle trouvee.")
        print(f"Cle trouvee : {key}")
        print(vigenere_decrypt(msg, key))
    else:
        run_investigation()


if __name__ == "__main__":
    main()
