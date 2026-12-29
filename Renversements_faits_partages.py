# -*- coding: utf-8 -*-
"""
LE THÉORÈME DES RENVERSEMENTS : QUAND UN MÊME FAIT SERT DANS PLUSIEURS RÈGLES
G. J. Kadouno - ORCID 0009-0009-2051-0351

Prolonge : « Le théorème des renversements », Zenodo, https://doi.org/10.5281/zenodo.25160366
Démonstrations : Renversements_faits_partages.pdf (même dépôt).

Usage : python3 Renversements_faits_partages.py
Python 3, bibliothèque standard uniquement.

CADRE
  Une règle a des conditions (des faits) et des exceptions (des règles). Elle
  s'applique quand toutes ses conditions sont prouvées et qu'aucune de ses
  exceptions ne s'applique. Un même fait peut figurer à plusieurs endroits : quand
  il change d'état, il change partout à la fois. Au départ, rien n'est prouvé ; à
  chaque étape, un seul fait change d'état ; le fait x change au plus k_x fois.
  M(N) est le nombre maximal de renversements de la règle principale N.

RÉSULTATS VÉRIFIÉS ICI
  1. Sans fait partagé, en une ligne. On donne à chaque condition x le rang k_x
     et à chaque exception E le rang M(E) + 1. Alors
         M(N) = 1 + e + 2 * somme des [(rang - 1) / 2],
     avec e = 1 si l'un des rangs est pair, 0 sinon.
  2. Avec des faits partagés, cette formule, appliquée comme si chaque apparition
     était un fait distinct, donne un plafond.
  3. Méthode exacte : nettoyer la règle, résumer chaque partie sans fait partagé
     à un seul compteur, puis explorer les compteurs restants. Elle est rapide
     quand peu de faits sont partagés.
  4. Il n'existe pas de méthode rapide générale (sauf si P = NP) : toute formule
     SAT se traduit en une règle à trois niveaux qui peut se renverser au moins
     une fois exactement quand la formule est satisfiable.
  5. C'est encore vrai quand chaque fait sert au plus deux fois. La difficulté
     des formules où chaque variable apparaît au plus deux fois est connue en
     informatique théorique ; on vérifie ici la version pour les règles à trois
     niveaux.
  6. Deux niveaux, preuves acquises (k = 1) : M vaut 1 sans exception, 0 si les
     conditions d'une exception figurent toutes parmi celles de la règle, 2 sinon.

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
from collections import Counter

# Une règle est un couple (conditions, exceptions) : un tuple de noms de faits et un
# tuple de règles. Un même nom de fait peut apparaître à plusieurs endroits.


def faits(regle):
    return list(regle[0]) + [x for e in regle[1] for x in faits(e)]


def s_applique(regle, prouves):
    return all(c in prouves for c in regle[0]) and not any(s_applique(e, prouves) for e in regle[1])


# ---------- Contrôle : exploration de tous les procès ----------
def exploration(regle, budget):
    noms = sorted(set(faits(regle)), key=repr)
    n = len(noms)
    verdict = [s_applique(regle, {noms[i] for i in range(n) if m >> i & 1}) for m in range(1 << n)]
    meilleur, maximum = {(0,) * n: 0}, 0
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


# ---------- Résultat 1 : compteurs et formule en une ligne ----------
# Un compteur (s, m) part de la valeur s et peut changer au plus m fois ; son rang est s + m.
def et(entrees):
    """Compteur équivalent au « et » de compteurs indépendants (théorème 1)."""
    if not entrees:
        return (1, 0)
    rangs = [s + m for s, m in entrees]
    if 0 in rangs:
        return (0, 0)
    s = int(all(x[0] for x in entrees))
    e = int(any(r % 2 == 0 for r in rangs))
    return (s, 1 + e + 2 * sum((r - 1) // 2 for r in rangs) - s)


def non(compteur):
    return (1 - compteur[0], compteur[1])


def sans_partage(regle, budget):
    """Compteur de la règle, chaque apparition étant traitée comme un fait distinct."""
    return et([(0, budget[c]) for c in regle[0]] + [non(sans_partage(e, budget)) for e in regle[1]])


def plafond(regle, budget):
    return sans_partage(regle, budget)[1]


# ---------- Résultat 3 : méthode exacte ----------
def nettoyer(regle, au_dessus=frozenset()):
    """Efface les faits déjà exigés plus haut. Renvoie la règle, ou True / False si elle est constante."""
    conditions, exceptions = set(regle[0]) - au_dessus, list(regle[1])
    while True:
        connus, gardees, change = au_dessus | conditions, [], False
        for e in exceptions:
            x = nettoyer(e, connus)
            if x is False:
                continue
            if x is True:
                return False
            if not x[0] and len(x[1]) == 1:
                conditions |= set(x[1][0][0])
                gardees += list(x[1][0][1])
                change = True
            else:
                gardees.append(x)
        exceptions = gardees
        if not change:
            break
    exceptions = sorted(set(exceptions), key=repr)
    if not conditions and not exceptions:
        return True
    return (tuple(sorted(conditions, key=repr)), tuple(exceptions))


def exacte(regle, budget):
    regle = nettoyer(regle)
    if regle is False:
        return 0
    occurrences = Counter(faits(regle))
    partages = sorted((x for x in occurrences if occurrences[x] > 1), key=repr)
    rang = {x: i for i, x in enumerate(partages)}
    compteurs = [(0, budget[x]) for x in partages]

    def condenser(r):
        prives = [(0, budget[c]) for c in r[0] if occurrences[c] == 1]
        lies = [rang[c] for c in r[0] if occurrences[c] > 1]
        actives = []
        for e in r[1]:
            if all(occurrences[f] == 1 for f in faits(e)):
                prives.append(non(sans_partage(e, budget)))
            else:
                actives.append(e)
        bloc = None
        if prives:
            c = et(prives)
            if c != (1, 0):
                bloc = len(compteurs)
                compteurs.append(c)
        return (lies, bloc, [condenser(e) for e in actives])

    arbre = condenser(regle)

    def valeur(r, x):
        return (all(x[i] for i in r[0]) and (r[1] is None or x[r[1]])
                and not any(valeur(e, x) for e in r[2]))

    n = len(compteurs)
    verdict = {x: valeur(arbre, x) for x in itertools.product((0, 1), repeat=n)}
    meilleur, maximum = {(0,) * n: 0}, 0
    for etat in itertools.product(*(range(c[1] + 1) for c in compteurs)):
        v = meilleur[etat]
        maximum = max(maximum, v)
        x = tuple((c[0] + k) & 1 for c, k in zip(compteurs, etat))
        for i in range(n):
            if etat[i] < compteurs[i][1]:
                suivant = etat[:i] + (etat[i] + 1,) + etat[i + 1:]
                y = x[:i] + (1 - x[i],) + x[i + 1:]
                w = v + (verdict[x] != verdict[y])
                if w > meilleur.get(suivant, -1):
                    meilleur[suivant] = w
    return maximum


# ---------- Résultats 4 et 5 : traductions de SAT ----------
# Une formule est une liste de clauses ; une clause, une liste de (variable, signe).
def traduction_3_niveaux(clauses):
    """Condition c ; une exception par clause : c et les variables niées, sauf les variables positives."""
    return (("c",), tuple((tuple(["c"] + sorted(v for v, s in cl if not s)),
                           tuple(((v,), ()) for v, s in cl if s)) for cl in clauses))


def traduction_deux_fois(n, clauses):
    """Règle à trois niveaux où chaque fait sert au plus deux fois."""
    pos = {v: [] for v in range(1, n + 1)}
    neg = {v: [] for v in range(1, n + 1)}
    exceptions = []
    for k, cl in enumerate(clauses):
        apparitions = []
        for v, s in cl:
            f = ("u" if s else "w", v, k)
            (pos if s else neg)[v].append(f)
            apparitions.append(f)
        exceptions.append((tuple(apparitions), ()))         # clause violée
    conditions = []
    for v in range(1, n + 1):
        if pos[v]:                                          # x, ou toutes ses apparitions positives
            conditions.append(("c", v))
            exceptions.append(((("c", v),), (((("x", v),), ()), (tuple(pos[v]), ()))))
        if neg[v]:                                          # non x, ou toutes ses apparitions négatives
            exceptions.append(((("x", v),), ((tuple(neg[v]), ()),)))
    return (tuple(conditions or [("c", 0)]), tuple(exceptions))


def satisfiable(n, clauses):
    return any(all(any(bool(a >> (v - 1) & 1) == s for v, s in cl) for cl in clauses)
               for a in range(1 << n))


def peut_valoir_1(regle):
    noms = sorted(set(faits(regle)), key=repr)
    return any(s_applique(regle, {noms[i] for i in range(len(noms)) if m >> i & 1})
               for m in range(1 << len(noms)))


def niveaux(regle):
    return 1 + max((niveaux(e) for e in regle[1]), default=0)


# ---------- Règles tirées au hasard ----------
def regle_au_hasard(h, n, q):
    r = h.randint(1, n)
    parent = [None] + [h.randrange(i) for i in range(1, r)]
    conditions = [set() for _ in range(r)]
    for i in range(n):
        conditions[i if i < r else h.randrange(r)].add(h.randrange(q))
    enfants = [[] for _ in range(r)]
    for i in range(1, r):
        enfants[parent[i]].append(i)

    def construire(i):
        return (tuple(sorted(conditions[i])), tuple(construire(j) for j in enfants[i]))
    return construire(0)


def formule_au_hasard(h, n, m, taille):
    return [[(v, h.random() < .5) for v in h.sample(range(1, n + 1), h.randint(1, min(n, taille)))]
            for _ in range(m)]


# ---------- Programme principal ----------
def main():
    h = random.Random(1)
    exact = True

    def ligne(texte, ok, total):
        nonlocal exact
        exact &= ok == total
        print(f"{texte} : {ok} cas conformes sur {total}")
        sys.stdout.flush()

    ok = 0
    for _ in range(3000):
        r = regle_au_hasard(h, h.randint(1, 6), 10 ** 6)
        b = {x: h.randint(1, 4) for x in faits(r)}
        ok += plafond(r, b) == exploration(r, b)
    ligne("1. Sans fait partagé, formule en une ligne = exploration complète", ok, 3000)

    ok2 = ok3 = 0
    for _ in range(3000):
        r = regle_au_hasard(h, h.randint(1, 9), h.randint(1, 7))
        b = {x: h.randint(1, 3) for x in faits(r)}
        if len(set(faits(r))) > 5:
            b = {x: min(k, 2) for x, k in b.items()}
        m = exploration(r, b)
        ok2 += plafond(r, b) >= m
        ok3 += exacte(r, b) == m
    ligne("2. Avec des faits partagés, la formule reste un plafond", ok2, 3000)
    ligne("3. Méthode exacte = exploration complète", ok3, 3000)

    ok = 0
    for _ in range(1000):
        n = h.randint(2, 6)
        cl = formule_au_hasard(h, n, h.randint(1, 20), 3)
        ok += (exploration(traduction_3_niveaux(cl), dict.fromkeys(["c", *range(1, n + 1)], 1)) >= 1) == satisfiable(n, cl)
    ligne("4. Trois niveaux : au moins un renversement <=> formule satisfiable", ok, 1000)

    ok = total = 0
    while total < 300:
        n = h.randint(1, 3)
        cl = formule_au_hasard(h, n, h.randint(1, 5), 3)
        r = traduction_deux_fois(n, cl)
        o = Counter(faits(r))
        if len(o) > 16:
            continue
        total += 1
        ok += max(o.values()) <= 2 and niveaux(r) <= 3 and peut_valoir_1(r) == satisfiable(n, cl)
    ligne("5. Chaque fait au plus deux fois : la règle peut valoir 1 <=> formule satisfiable", ok, total)

    ok = 0
    for _ in range(2000):
        q = h.randint(1, 7)
        conditions = set(h.sample(range(q), h.randint(1, q)))
        exceptions = [set(h.sample(range(q), h.randint(1, q))) for _ in range(h.randint(0, 4))]
        r = (tuple(conditions), tuple((tuple(e), ()) for e in exceptions))
        attendu = 1 if not exceptions else 0 if any(e <= conditions for e in exceptions) else 2
        ok += exploration(r, dict.fromkeys(range(q), 1)) == attendu
    ligne("6. Deux niveaux, preuves acquises : 0, 1 ou 2", ok, 2000)

    print("Exemple : une même faute F écarte la force majeure E et la clause limitative L")
    regle = (("C",), ((("E",), ((("F",), ()),)), (("L",), ((("F",), ()),))))
    for k in range(1, 5):
        b = dict.fromkeys("CEFL", k)
        p, m, x = plafond(regle, b), exacte(regle, b), exploration(regle, b)
        exact &= (p, m, x) == ((5, 10, 15, 20)[k - 1], (3, 8, 11, 16)[k - 1], m)
        print(f"   k = {k} : plafond {p}, méthode exacte {m}, exploration complète {x}")

    print("Toutes les vérifications sont conformes." if exact else "ÉCART DÉTECTÉ.")
    return 0 if exact else 1


if __name__ == "__main__":
    sys.exit(main())
