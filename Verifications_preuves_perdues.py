# Vérifications du « théorème des renversements » quand une preuve peut se perdre
# G. J. Kadouno
#
# Usage : python3 Verifications_preuves_perdues.py
#
# Règle en arbre : nœud = (c, (exceptions)) avec c conditions (faits distincts).
# Verdict = ET(conditions) et aucune exception ne s'applique. Fait non prouvé = 0.
# Procès : à chaque étape, un seul fait change d'état (prouvé <-> non prouvé) ;
# chaque fait change d'état au plus k fois ; au départ, rien n'est prouvé.
# Théorème : le nombre maximal de renversements vaut
#   (k-1)n + 2d + g  si k est impair,
#   (k-2)n + 2r      si k est pair,
# avec n faits, r règles, d règles écartées quand tout est prouvé,
# g = 1 si la règle principale l'emporte, 0 sinon.
import itertools, sys
from functools import lru_cache


# ---------- Formes d'arbres ----------
@lru_cache(None)
def formes(taille):
    res = []
    for c in range(1, taille + 1):
        for enfants in multiensembles(taille - c, taille - c):
            res.append((c, enfants))
    return tuple(res)


def taille_de(t):
    return t[0] + sum(taille_de(e) for e in t[1])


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
    ids = list(range(len(acc), len(acc) + t[0]))
    acc.extend(ids)
    return (ids, [construire(e, acc) for e in t[1]])


def verdict(b, x):
    return all(x >> i & 1 for i in b[0]) and not any(verdict(e, x) for e in b[1])


def gagnante(t):
    return not any(gagnante(e) for e in t[1])


def ecartees(t):
    return (0 if gagnante(t) else 1) + sum(ecartees(e) for e in t[1])


def regles(t):
    return 1 + sum(regles(e) for e in t[1])


def faits(t):
    return t[0] + sum(faits(e) for e in t[1])


# ---------- Formule du théorème ----------
def formule(t, k):
    n, r, d, g = faits(t), regles(t), ecartees(t), int(gagnante(t))
    if k % 2:
        return (k - 1) * n + 2 * d + g
    return (k - 2) * n + 2 * r


# ---------- Maximum par exploration complète de tous les procès ----------
def force_brute(t, k):
    acc = []
    b = construire(t, acc)
    n = len(acc)
    f = [verdict(b, m) for m in range(1 << n)]
    base = k + 1
    puiss = [base ** i for i in range(n)]
    total = base ** n
    meilleur = [-1] * total
    meilleur[0] = 0
    for s in range(total):
        if meilleur[s] < 0:
            continue
        chiffres, m, x = [], 0, s
        for i in range(n):
            c = x % base
            x //= base
            chiffres.append(c)
            if c % 2:
                m |= 1 << i
        for i in range(n):
            if chiffres[i] < k:
                u = s + puiss[i]
                v = meilleur[s] + (f[m] != f[m ^ (1 << i)])
                if v > meilleur[u]:
                    meilleur[u] = v
    return max(meilleur)


# ---------- Calcul règle par règle (propositions 1 et 2), sans la formule ----------
def phi(t, k):
    H = (k - 1) // 2
    c, enfants = t
    sous = [phi(e, k) for e in enfants]
    p1 = c * H + sum(s0 for s0, _ in sous)
    options = []
    for _ in range(c):
        o = [(H, False), (0, False)]
        if k >= 2:
            o.append((H - 1 if k % 2 else H, True))
        options.append(o)
    for s0, s1 in sous:
        options.append([(s0, False), (s1, True)])
    meilleur = None
    for choix in itertools.product(*options):
        if any(fin for _, fin in choix):
            somme = sum(x for x, _ in choix)
            meilleur = somme if meilleur is None else max(meilleur, somme)
    p0 = 0 if meilleur is None else max(0, 1 + meilleur)
    return p0, p1


def par_recurrence(t, k):
    p0, p1 = phi(t, k)
    return max(2 * p0, 2 * p1 + 1)


# ---------- Programme principal ----------
if __name__ == "__main__":
    plan = ((1, 7), (2, 8), (3, 6), (4, 5), (5, 4), (6, 4), (7, 3), (8, 3))
    tout_va_bien = True
    print("Formule du théorème contre exploration complète :")
    for k, tmax in plan:
        ok = tot = rec = 0
        for taille in range(1, tmax + 1):
            for t in formes(taille):
                m = force_brute(t, k)
                tot += 1
                ok += m == formule(t, k)
                rec += m == par_recurrence(t, k)
        tout_va_bien &= ok == tot == rec
        print(f"  k = {k} : formes jusqu'à {tmax} faits : {tot} ; formule conforme : {ok} ; "
              f"calcul règle par règle conforme : {rec}")
        sys.stdout.flush()

    vices = (1, ((1, ((1, ()),)),))
    print("Garantie des vices cachés (n = 3, r = 3, d = 1, g = 1) :")
    for k in range(1, 5):
        m = force_brute(vices, k)
        tout_va_bien &= m == formule(vices, k)
        print(f"  k = {k} : {m} renversements au plus (formule : {formule(vices, k)})")

    exemple = (3, ((2, ((1, ()), (1, ((2, ()),)))), (1, ((1, ()),))))
    print("Force majeure et clause limitative (n = 11, r = 7, d = 3, g = 1) :")
    for k in range(1, 5):
        f_k, r_k = formule(exemple, k), par_recurrence(exemple, k)
        ligne = f"  k = {k} : formule {f_k}, calcul règle par règle {r_k}"
        if k <= 2:
            m = force_brute(exemple, k)
            ligne += f", exploration complète {m}"
            tout_va_bien &= m == f_k
        tout_va_bien &= f_k == r_k
        print(ligne)

    print("Toutes les vérifications sont conformes." if tout_va_bien else "ÉCART DÉTECTÉ.")
