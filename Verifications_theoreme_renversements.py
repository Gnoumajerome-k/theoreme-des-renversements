# Vérifications du « théorème des renversements »
# G. J. Kadouno, 13 décembre 2026
#
# Usage : python3 Verifications_theoreme_renversements.py [nombre_max_de_faits]
# (11 faits : 52 641 formes, quelques minutes ; 9 faits par défaut, quelques secondes)
#
# Règle en arbre : nœud = (k, (sous-arbres)) avec k conditions (faits distincts) et des exceptions.
# Verdict = ET(conditions) et aucune exception ne s'applique. Fait non prouvé = 0.
# Théorème : décroissance max d = nombre de règles écartées quand tout est prouvé ;
#            alternance max a = 2d + [la règle principale l'emporte].
import itertools, random, sys
from functools import lru_cache

# ---------- Formes d'arbres ----------
@lru_cache(None)
def formes(taille):
    res = []
    for k in range(1, taille + 1):
        for enfants in multiensembles(taille - k, taille - k):
            res.append((k, enfants))
    return tuple(res)

def taille_de(t):
    return t[0] + sum(taille_de(c) for c in t[1])

@lru_cache(None)
def multiensembles(total, maxpart):
    if total == 0:
        return ((),)
    res = []
    for s in range(min(total, maxpart), 0, -1):
        for t in formes(s):
            for reste in multiensembles(total - s, s):
                if reste and taille_de(reste[0]) == s and reste[0] > t:
                    continue
                res.append((t,) + reste)
    return tuple(res)

def construire(t, acc):
    ids = list(range(len(acc), len(acc) + t[0])); acc.extend(ids)
    return (ids, [construire(c, acc) for c in t[1]])

def verdict(b, x):
    return all(x >> i & 1 for i in b[0]) and not any(verdict(c, x) for c in b[1])

def gagnante(t):  # étiquetage final : gagnante ssi aucune exception gagnante
    return not any(gagnante(c) for c in t[1])

def ecartees(t):  # d = nombre de règles écartées
    return (0 if gagnante(t) else 1) + sum(ecartees(c) for c in t[1])

# ---------- Maximum par force brute sur toutes les chaînes ----------
def force_brute(t, ordre_naturel=False):
    acc = []; b = construire(t, acc); L = len(acc)
    besoin = [0] * L
    if ordre_naturel:
        def parents(n):
            for c in n[1]:
                for i in c[0]:
                    besoin[i] = sum(1 << j for j in n[0])
                parents(c)
        parents(b)
    f = [verdict(b, x) for x in range(1 << L)]
    alt = [-1] * (1 << L); dec = [-1] * (1 << L); alt[0] = dec[0] = 0
    for x in sorted(range(1 << L), key=lambda v: bin(v).count("1")):
        if alt[x] < 0:
            continue
        for i in range(L):
            if not x >> i & 1 and (x & besoin[i]) == besoin[i]:
                y = x | 1 << i
                alt[y] = max(alt[y], alt[x] + (f[x] != f[y]))
                dec[y] = max(dec[y], dec[x] + (f[x] and not f[y]))
    return max(alt), max(dec)

# ---------- Réécriture à d négations (lemme 2) ----------
def P(b): return not any(P(c) for c in b[1])
def pos(b):
    C = [("fait", i) for i in b[0]]
    if not b[1]: return ("et", C)
    if P(b): return ("et", C + [neg(c) for c in b[1]])
    return ("et", C + [("non", ("ou", [pos(c) for c in b[1]]))])
def neg(b):
    return ("ou", [("non", ("et", [("fait", i) for i in b[0]]))] + [pos(c) for c in b[1]])
def evf(F, x):
    k = F[0]
    if k == "fait": return bool(x >> F[1] & 1)
    if k == "et": return all(evf(g, x) for g in F[1])
    if k == "ou": return any(evf(g, x) for g in F[1])
    return not evf(F[1], x)
def negations(F):
    if F[0] == "non": return 1 + negations(F[1])
    if F[0] in ("et", "ou"): return sum(negations(g) for g in F[1])
    return 0

def main():
    maxf = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    n = ok = 0
    for taille in range(1, maxf + 1):
        for t in formes(taille):
            a, d = force_brute(t); n += 1
            if (a, d) == (2 * ecartees(t) + gagnante(t), ecartees(t)):
                ok += 1
            else:
                print("ÉCART", t, a, d); return
        print(f"{taille:2d} faits : {len(formes(taille)):6d} formes, cumul {ok}/{n} conformes", flush=True)

    m = 0
    for taille in range(1, min(maxf, 10) + 1):
        for t in formes(taille):
            assert force_brute(t, ordre_naturel=True)[0] == 2 * ecartees(t) + gagnante(t)
            m += 1
    print(f"ordre naturel : {m}/{m} formes atteignent la borne")

    random.seed(11); r = 0
    def hasard(p):
        return (random.randint(1, 2), tuple(hasard(p - 1) for _ in range(random.randint(0, 3 if p else 0))))
    while r < 2000:
        t = hasard(random.randint(0, 4)); acc = []; b = construire(t, acc)
        if len(acc) > 14: continue
        F = pos(b)
        assert all(evf(F, x) == verdict(b, x) for x in range(1 << len(acc)))
        assert negations(F) == ecartees(t)
        r += 1
    print(f"réécriture à d négations : {r}/{r} règles équivalentes")

    # Exemple : art. 1231-1, 1351, 1351-1, clause limitative, faute lourde
    noms = "C1 C2 C3 F1 F2 S M P1 P2 L G".split()
    def arbre(v):
        med = v["M"] and not (v["P1"] and v["P2"])
        fm = v["F1"] and v["F2"] and not v["S"] and not med
        return v["C1"] and v["C2"] and v["C3"] and not fm and not (v["L"] and not v["G"])
    def reecrit(v):
        return (v["C1"] and v["C2"] and v["C3"]
                and ((not (v["F1"] and v["F2"])) or v["S"] or (v["M"] and not (v["P1"] and v["P2"])))
                and ((not v["L"]) or v["G"]))
    assert all(arbre(dict(zip(noms, c))) == reecrit(dict(zip(noms, c))) for c in itertools.product([0, 1], repeat=11))
    ex = (3, ((2, ((1, ()), (1, ((2, ()),)))), (1, ((1, ()),))))
    print("exemple 1351 : renversements max =", force_brute(ex)[0], "; d =", ecartees(ex), "; réécriture à 3 négations équivalente")

if __name__ == "__main__":
    main()
