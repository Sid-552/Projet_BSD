# TP 2 — CryptoBox, brique 2 : Vigenère et casseur automatique

Implémentation en Python (sans bibliothèque cryptographique externe) du chiffrement/déchiffrement de Vigenère et de son casseur par analyse de fréquence.

## Lancer le programme

```bash
cd "tp 2"

# Chiffrement / déchiffrement (Partie A)
python3 vigenere.py enc "ATTAQUE A L'AUBE" CLE
python3 vigenere.py dec "CEXCBYG L P'CFFG" CLE

# Casser un texte chiffré avec longueur de clé L connue (Partie B)
python3 vigenere.py break --file texte_chiffre.txt 6

# Casser un texte chiffré avec longueur de clé inconnue (Bonus, L=2..10)
python3 vigenere.py auto --file texte_bonus.txt

# Lancer les tests unitaires (vecteurs de l'énoncé + casseur)
python3 -m unittest test_vigenere.py -v
```

## Fonctionnement des algorithmes

### Partie A — Module Vigenère (`vigenere_encrypt` / `vigenere_decrypt`)
1. **Normalisation** (`normalize`) : le texte est mis en majuscules et les accents courants sont retirés (`Clé à l'école` → `CLE A L'ECOLE`).
2. **Conservation de la ponctuation** : les espaces, chiffres et signes de ponctuation sont recopiés tels quels.
3. **Décalage lettre par lettre** : l'indice dans la clé n'avance que lorsqu'une lettre `A-Z` est rencontrée. Pour chiffrer on calcule `(rang(lettre) + rang(cle)) mod 26`, et pour déchiffrer `(rang(lettre) - rang(cle)) mod 26`.

### Partie B — Casseur de Vigenère (`break_vigenere`)
1. On extrait uniquement les lettres `A-Z` du texte chiffré (`letters_only`).
2. On découpe ces lettres en `L` colonnes (`letters[col::L]`), correspondant chacune à un même décalage de César.
3. Dans chaque colonne, la lettre la plus fréquente est supposée correspondre au `E` français.
4. La lettre de clé de la colonne vaut `(rang(lettre_max) - rang('E')) mod 26`.
5. Les `L` lettres assemblées forment la clé, qu'on valide en déchiffrant le texte avec la Partie A.

### Bonus — Longueur de clé inconnue (`break_vigenere_auto`)
On exécute `break_vigenere` pour chaque longueur `L` de `2` à `10`, puis on évalue le texte déchiffré avec un score du $\chi^2$ (`french_chi2`) comparé aux fréquences des lettres en français. On sélectionne la plus petite longueur `L` dont le score est proche du minimum global (ce qui évite de retenir un multiple `2*L`).
