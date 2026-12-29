# -*- coding: utf-8 -*-
"""
LE THÉORÈME DES RENVERSEMENTS : UN BUDGET PROPRE À CHAQUE FAIT
G. J. Kadouno - ORCID 0009-0009-2051-0351

Prolonge : « Le théorème des renversements : combien de fois un procès peut
se retourner », Zenodo, https://doi.org/10.5281/zenodo.25160367

Usage : python3 Renversements_budgets_individuels.py
Python 3, bibliothèque standard uniquement.

CADRE
  Une règle a des conditions (des faits, au moins un) et des exceptions, qui
  sont elles-mêmes des règles. Elle s'applique quand toutes ses conditions sont
  prouvées et qu'aucune de ses exceptions ne s'applique. Chaque fait apparaît
  une seule fois. Au départ, rien n'est prouvé. À chaque étape, un seul fait
  change d'état (prouvé <-> non prouvé). Le fait i change d'état au plus k_i
  fois, avec k_i >= 1. Un renversement est un changement de la valeur de la
  règle principale.

DÉFINITION
  En partant du bas de l'arbre, une règle est FRAGILE si l'une au moins de ses
  conditions a un budget pair, ou si l'une au moins de ses exceptions n'est pas
  fragile.

THÉORÈME
  Le nombre maximal de renversements vaut exactement
      M = 2 * somme des [(k_i - 1) / 2]  +  2D  +  G
  où [x] est la partie entière de x, D le nombre de règles fragiles, et G = 1
  si la règle principale n'est pas fragile, 0 sinon.

CAS PARTICULIERS (même budget k pour tous ; n faits, r règles)
  k impair : fragile = écartée quand tout est prouvé, M = (k-1)n + 2d + g.
  k pair   : toutes les règles sont fragiles,         M = (k-2)n + 2r.

DÉMONSTRATION
  Une chute est un passage de 1 à 0 ; elle est finale si la valeur reste ensuite
  à 0 jusqu'à la fin. Posons h_i = [(k_i - 1) / 2]. Pour une règle N, notons
  T(N) la somme des h_i et D(N) le nombre de règles fragiles dans l'arbre de N,
  f(N) = 1 si N est fragile, 0 sinon, et P1(N), P0(N) le nombre maximal de
  chutes de N quand N finit à 1, ou à 0.

  1. Porte « et ». N est le « et » de ses conditions et des négations de ses
     exceptions. Comme chaque fait apparaît une seule fois, une seule entrée au
     plus change à chaque étape. Chaque chute de N vient donc de la chute d'une
     entrée, les autres valant 1. Deux chutes finales d'entrées ne peuvent pas
     compter toutes les deux : après la première, une entrée reste à 0. Les
     chutes de N sont donc au plus le total des chutes non finales des entrées,
     plus 1 si une entrée a une chute finale.
  2. Apport d'une condition. Prouvée à la fin : au plus h_i chutes non finales.
     Perdue à la fin (chute finale) : au plus h_i si k_i est pair, h_i - 1 si
     k_i est impair et >= 3 ; impossible si k_i = 1. Jamais prouvée : N reste à 0.
  3. Apport d'une exception E. Une chute de « non E » est une montée de E. Si E
     finit à 0 : au plus P0(E) chutes, non finales. Si E finit à 1 : au plus
     P1(E) chutes non finales, et une chute finale.
  4. Ces bornes sont atteintes. On prouve d'abord les conditions de N, puis on
     fait jouer à chaque entrée son meilleur parcours, l'une après l'autre,
     pendant que les autres valent 1. On garde les chutes finales pour la fin.
     Les faits étant distincts, chacun respecte son propre budget. D'où :
        P1(N) = somme des h_i de N + somme des P0(E) ;
        P0(N) = 1 + la même somme - c, où c est le coût minimal pour obtenir au
        moins une chute finale (P0(N) = 0 si aucune n'est possible).
  5. Récurrence : P0(N) = T(N) + D(N) et P1(N) = T(N) + D(N) - f(N).
     Supposons-le pour les exceptions. Alors P1(N) = T(N) + somme des D(E), soit
     T(N) + D(N) - f(N). Une chute finale coûte 0 par une condition de budget
     pair, 1 par une condition de budget impair >= 3, et P0(E) - P1(E) = f(E)
     par une exception E. Donc c = 0 exactement quand N est fragile ; sinon
     c = 1, et P0(N) = T(N) + D(N) dans les deux cas. Si aucune chute finale
     n'est possible, N n'a pas d'exception et tous ses budgets valent 1 : alors
     T(N) = D(N) = 0 et P0(N) = 0, comme annoncé.
  6. Une règle qui part de 0 change de valeur 2 * chutes + (valeur finale) fois.
     Donc M = max(2 P0, 2 P1 + 1), soit 2(T + D) si la règle principale est
     fragile et 2(T + D) + 1 sinon. C'est le théorème.

ENGLISH SUMMARY
  A legal rule is a tree of conditions (facts) and exceptions (rules). Each fact
  appears once; fact i may change status at most k_i times. Bottom-up, call a
  rule FRAGILE if at least one of its conditions has an even budget, or at least
  one of its exceptions is not fragile. Then the exact maximum number of verdict
  reversals is
      M = 2 * sum of floor((k_i - 1) / 2) + 2D + G,
  where D is the number of fragile rules and G = 1 if the main rule is not
  fragile, 0 otherwise. This script checks the formula against an exhaustive
  exploration of all trials.

Licence MIT - Copyright (c) 2026 G. J. Kadouno
Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in the
Software without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so, subject to the
following conditions: The above copyright notice and this permission notice shall
be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
import itertools
import random
import sys
from functools import lru_cache

# Une règle est un couple (conditions, exceptions) :
#   conditions : liste de noms de faits ; exceptions : liste de règles.


# ---------- La formule ----------
def analyser(regle, budget):
    """Renvoie (somme des [(k-1)/2], nombre de règles fragiles, fragile ?)."""
    conditions, exceptions = regle
    total = sum((budget[c] - 1) // 2 for c in conditions)
    fragiles = 0
    fragile = any(budget[c] % 2 == 0 for c in conditions)
    for e in exceptions:
        t, d, f = analyser(e, budget)
        total += t
        fragiles += d
        fragile = fragile or not f
    return total, fragiles + int(fragile), fragile


def renversements_max(regle, budget):
    """Nombre maximal de renversements, par la formule du théorème."""
    total, fragiles, fragile = analyser(regle, budget)
    return 2 * total + 2 * fragiles + int(not fragile)


# ---------- Le contrôle : exploration de tous les procès ----------
def faits(regle):
    return list(regle[0]) + [x for e in regle[1] for x in faits(e)]


def s_applique(regle, prouves):
    return (all(c in prouves for c in regle[0])
            and not any(s_applique(e, prouves) for e in regle[1]))


def exploration(regle, budget):
    """Même nombre, sans la formule, en essayant tous les procès possibles."""
    noms = faits(regle)
    n = len(noms)
    verdict = [s_applique(regle, {noms[i] for i in range(n) if m >> i & 1})
               for m in range(1 << n)]
    meilleur = {(0,) * n: 0}
    maximum = 0
    # L'ordre lexicographique visite chaque état après tous ses prédécesseurs.
    for etat in itertools.product(*(range(budget[x] + 1) for x in noms)):
        v = meilleur[etat]
        maximum = max(maximum, v)
        m = sum((c & 1) << i for i, c in enumerate(etat))
        for i in range(n):
            if etat[i] < budget[noms[i]]:
                suivant = etat[:i] + (etat[i] + 1,) + etat[i + 1:]
                w = v + (verdict[m] != verdict[m ^ (1 << i)])
                if w > meilleur.get(suivant, -1):
                    meilleur[suivant] = w
    return maximum


# ---------- Toutes les formes de règles à n faits ----------
@lru_cache(None)
def formes(n):
    return tuple((c, e) for c in range(1, n + 1) for e in familles(n - c, n - c))


@lru_cache(None)
def familles(total, plafond):
    if total == 0:
        return ((),)
    res = []
    for s in range(min(total, plafond), 0, -1):
        for f in formes(s):
            for suite in familles(total - s, s):
                if suite and poids(suite[0]) == s and suite[0] > f:
                    continue
                res.append((f,) + suite)
    return tuple(res)


def poids(forme):
    return forme[0] + sum(poids(e) for e in forme[1])


def nommer(forme, compteur=None):
    compteur = compteur if compteur is not None else itertools.count()
    conditions = [next(compteur) for _ in range(forme[0])]
    return conditions, [nommer(e, compteur) for e in forme[1]]


# ---------- Programme principal ----------
def main():
    exact = True

    print("1. Toutes les formes de règles, tous les budgets possibles")
    for n, kmax in ((1, 6), (2, 6), (3, 5), (4, 4), (5, 3), (6, 2)):
        ok = total = 0
        for forme in formes(n):
            regle = nommer(forme)
            for ks in itertools.product(range(1, kmax + 1), repeat=n):
                total += 1
                ok += renversements_max(regle, ks) == exploration(regle, ks)
        exact &= ok == total
        print(f"   {n} fait(s), budgets de 1 à {kmax} : {ok} cas conformes sur {total}")
        sys.stdout.flush()

    print("2. Règles et budgets tirés au hasard (7 faits, budgets de 1 à 4)")
    hasard = random.Random(1)
    ok, total = 0, 300
    for _ in range(total):
        regle = nommer(hasard.choice(formes(7)))
        ks = [hasard.randint(1, 4) for _ in range(7)]
        ok += renversements_max(regle, ks) == exploration(regle, ks)
    exact &= ok == total
    print(f"   {ok} cas conformes sur {total}")

    print("3. Budget identique pour tous : on retrouve les deux formules connues")
    ok = total = 0
    for n in range(1, 8):
        for forme in formes(n):
            regle = nommer(forme)
            _, d, ecartee = analyser(regle, [1] * n)
            r = analyser(regle, [2] * n)[1]
            for k in range(1, 9):
                attendu = ((k - 1) * n + 2 * d + int(not ecartee) if k % 2
                           else (k - 2) * n + 2 * r)
                total += 1
                ok += renversements_max(regle, [k] * n) == attendu
    exact &= ok == total
    print(f"   {ok} cas conformes sur {total}")

    print("4. Exemple : force majeure et clause limitative")
    mise_en_demeure = (["M"], [(["P1", "P2"], [])])
    force_majeure = (["F1", "F2"], [(["S"], []), mise_en_demeure])
    clause = (["L"], [(["G"], [])])
    responsabilite = (["C1", "C2", "C3"], [force_majeure, clause])
    # Budgets donnés à titre d'illustration : 1 pour un fait établi par un écrit
    # et supposé acquis, 2 pour un fait qui peut être prouvé puis perdu, 3 pour
    # un fait qui peut aussi être prouvé de nouveau.
    budget = {"C1": 1, "C2": 2, "C3": 2, "F1": 1, "F2": 2, "S": 2,
              "M": 1, "P1": 2, "P2": 2, "L": 1, "G": 3}
    t, d, f = analyser(responsabilite, budget)
    m, e = renversements_max(responsabilite, budget), exploration(responsabilite, budget)
    exact &= m == e
    print(f"   somme des [(k-1)/2] = {t}, D = {d}, G = {int(not f)}")
    print(f"   formule : {m} renversements au plus ; exploration complète : {e}")

    print("Toutes les vérifications sont conformes." if exact else "ÉCART DÉTECTÉ.")
    return 0 if exact else 1


if __name__ == "__main__":
    sys.exit(main())
