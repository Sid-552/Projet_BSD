# TP 3 — CryptoBox, brique 3 : RSA jouet et empreintes SHA-256

Implémentation en Python d'un module RSA jouet (entièrement manuel, sans bibliothèque RSA ni `pow(m, e, n)`) et d'un module d'empreintes SHA-256 (`hashlib`).

## Lancer le programme

```bash
cd "tp 3"

# Partie A — RSA jouet
python3 rsa_sha256.py keygen 5 11 3
python3 rsa_sha256.py enc-num 9 3 55
python3 rsa_sha256.py dec-num 14 27 55
python3 rsa_sha256.py enc-word BSD 3 55
python3 rsa_sha256.py dec-word 27 55 1 2 27

# Casser un RSA jouet à partir de la clé publique (n, e)
python3 rsa_sha256.py crack-rsa 17711 5 17442 3125 17073 17442 15513 1024 14270 3125

# Partie B — Empreintes SHA-256
python3 rsa_sha256.py hash-text BSD
python3 rsa_sha256.py hash-file README.md
python3 rsa_sha256.py compare fichier1.txt fichier2.txt

# Bonus — Force brute SHA-256 (4 lettres majuscules)
python3 rsa_sha256.py crack-hash cbaef263f7cc8a7e309d0faa10eb355d93a5176c5015459bf1e735e6f4796056

# Lancer les tests unitaires (vecteurs de l'énoncé)
python3 -m unittest test_rsa_sha256.py -v
```

## Fonctionnement des algorithmes

### Partie A — RSA jouet
1. **Génération de clés (`rsa_keygen`)** : calcule $n = p \times q$ et $\varphi(n) = (p - 1)(q - 1)$, vérifie qu'aucun diviseur de `2` à `e` ne divise à la fois `e` et $\varphi(n)$, puis cherche `d = 1, 2, 3…` tel que $(e \times d) \bmod \varphi(n) = 1$.
2. **Exponentiation modulaire (`puissance_mod`)** : part de `r = 1` et répète `e` fois `r = (r * m) % n`, sans utiliser `pow(m, e, n)`.
3. **Chiffrement / déchiffrement de mots** : chaque lettre est convertie en entier (`A=0 … Z=25`) et chiffrée séparément (nécessite $n > 25$).
4. **Casse RSA (`crack_rsa`)** : factorise $n$ en testant les diviseurs $2, 3, 4\dots$ pour retrouver $p$ et $q$, puis recalcule $\varphi(n)$ et la clé privée $d$.

### Partie B — Empreintes SHA-256
1. **`sha256_text` / `sha256_file`** : utilise `hashlib.sha256` pour calculer l'empreinte hexadécimale d'une chaîne UTF-8 ou d'un fichier lu par blocs.
2. **`compare_files`** : compare les empreintes SHA-256 de deux fichiers pour déterminer s'ils sont identiques ou modifiés.
3. **`crack_sha256_4letters`** : énumère les $26^4 = 456\,976$ combinaisons de `AAAA` à `ZZZZ` jusqu'à retrouver l'empreinte cible.
