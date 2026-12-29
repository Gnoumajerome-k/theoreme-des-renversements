# Le théorème des renversements — vérifications

Scripts de vérification de l'article « Le théorème des renversements : combien de fois un procès peut se retourner » (G. J. Kadouno).

Article publié sur Zenodo : [doi.org/10.5281/zenodo.25160367](https://doi.org/10.5281/zenodo.25160367)

## Le résultat

Une règle juridique est vue comme un arbre : elle a des conditions et des exceptions, et chaque exception est elle-même une règle qui peut avoir ses propres exceptions. Un fait non prouvé compte comme absent (charge de la preuve). Au cours du procès, les faits changent d'état un par un, et le verdict provisoire peut changer à chaque étape.

On note n le nombre de faits, r le nombre de règles, d le nombre de règles écartées quand tous les faits sont prouvés, et g = 1 si la règle principale l'emporte, 0 sinon.

- Si une preuve apportée reste acquise, le verdict peut se retourner au plus 2d + g fois, dont d fois au détriment du demandeur.
- Si chaque fait peut changer d'état au plus k fois (prouvé, perdu, prouvé de nouveau…), le maximum vaut (k − 1)n + 2d + g pour k impair et (k − 2)n + 2r pour k pair.
- Si chaque fait i a son propre budget kᵢ, le maximum vaut 2 Σ ⌊(kᵢ − 1)/2⌋ + 2D + G. En partant du bas de l'arbre, une règle est dite fragile si l'une de ses conditions a un budget pair, ou si l'une de ses exceptions n'est pas fragile ; D est le nombre de règles fragiles, et G = 1 si la règle principale n'est pas fragile, 0 sinon.
- Ces maxima sont toujours atteints, y compris en suivant l'ordre naturel du procès.

## Les scripts

Python 3, bibliothèque standard uniquement : rien à installer.

### `Verifications_theoreme_renversements.py` — preuve acquise (k = 1)

```
python3 Verifications_theoreme_renversements.py [nombre_max_de_faits]
```

Par défaut, 9 faits (quelques secondes). Avec 11 faits (52 641 formes d'arbre), quelques minutes. Le script vérifie :

1. pour chaque forme d'arbre, le maximum de renversements et de chutes du verdict sur tous les ordres de preuve ;
2. que l'ordre naturel du procès atteint ce maximum ;
3. que chaque règle se réécrit avec exactement d négations ;
4. l'exemple des articles 1231-1, 1351 et 1351-1 du Code civil : d = 3, 7 renversements.

### `Verifications_preuves_perdues.py` — preuve qui peut se perdre (k quelconque)

```
python3 Verifications_preuves_perdues.py
```

Environ dix secondes. Le script vérifie :

1. pour k de 1 à 8 et pour chaque forme d'arbre jusqu'à la taille indiquée, que le maximum obtenu en explorant tous les procès possibles est égal à la formule ;
2. que le calcul règle par règle de la démonstration, programmé sans la formule finale, donne le même résultat ;
3. l'exemple de la garantie des vices cachés (3, 6, 9 et 12 renversements pour k = 1 à 4) ;
4. l'exemple de la force majeure et de la clause limitative (7, 14, 29 et 36 renversements pour k = 1 à 4).

Résultat attendu :

```
Formule du théorème contre exploration complète :
  k = 1 : formes jusqu'à 7 faits : 498 ; formule conforme : 498 ; calcul règle par règle conforme : 498
  k = 2 : formes jusqu'à 8 faits : 1540 ; formule conforme : 1540 ; calcul règle par règle conforme : 1540
  k = 3 : formes jusqu'à 6 faits : 166 ; formule conforme : 166 ; calcul règle par règle conforme : 166
  k = 4 : formes jusqu'à 5 faits : 58 ; formule conforme : 58 ; calcul règle par règle conforme : 58
  k = 5 : formes jusqu'à 4 faits : 21 ; formule conforme : 21 ; calcul règle par règle conforme : 21
  k = 6 : formes jusqu'à 4 faits : 21 ; formule conforme : 21 ; calcul règle par règle conforme : 21
  k = 7 : formes jusqu'à 3 faits : 8 ; formule conforme : 8 ; calcul règle par règle conforme : 8
  k = 8 : formes jusqu'à 3 faits : 8 ; formule conforme : 8 ; calcul règle par règle conforme : 8
Garantie des vices cachés (n = 3, r = 3, d = 1, g = 1) :
  k = 1 : 3 renversements au plus (formule : 3)
  k = 2 : 6 renversements au plus (formule : 6)
  k = 3 : 9 renversements au plus (formule : 9)
  k = 4 : 12 renversements au plus (formule : 12)
Force majeure et clause limitative (n = 11, r = 7, d = 3, g = 1) :
  k = 1 : formule 7, calcul règle par règle 7, exploration complète 7
  k = 2 : formule 14, calcul règle par règle 14, exploration complète 14
  k = 3 : formule 29, calcul règle par règle 29
  k = 4 : formule 36, calcul règle par règle 36
Toutes les vérifications sont conformes.
```

### `Renversements_budgets_individuels.py` — un budget propre à chaque fait

```
python3 Renversements_budgets_individuels.py
```

Environ dix secondes. L'énoncé et la démonstration complète figurent en tête du fichier. Script publié sur Zenodo : [doi.org/10.5281/zenodo.25756002](https://doi.org/10.5281/zenodo.25756002). Le script vérifie :

1. pour toutes les formes de règles jusqu'à 6 faits et tous les budgets jusqu'à une limite fixée, que la formule est égale au maximum obtenu en explorant tous les procès possibles (19 934 cas) ;
2. la même égalité sur 300 règles à 7 faits, avec des budgets tirés au hasard ;
3. que l'on retrouve les deux formules précédentes quand tous les budgets sont égaux ;
4. l'exemple de la force majeure et de la clause limitative, avec des budgets différents (12 renversements au plus).

### `Renversements_faits_partages.py` — quand un même fait sert dans plusieurs règles

```
python3 Renversements_faits_partages.py
```

Quelques secondes. Les démonstrations figurent dans `Renversements_faits_partages.pdf`. Le script vérifie, contre l'exploration complète des procès :

1. la formule en une ligne, sans fait partagé : chaque condition x a le rang kₓ, chaque exception E le rang M(E) + 1, et M = 1 + e + 2 Σ ⌊(rang − 1)/2⌋, où e = 1 si l'un des rangs est pair ;
2. qu'avec des faits partagés, cette formule reste un plafond ;
3. une méthode exacte, rapide quand peu de faits sont partagés ;
4. qu'il n'existe pas de méthode rapide générale, sauf si P = NP : toute formule SAT se traduit en une règle à trois niveaux qui peut se renverser exactement quand la formule est satisfiable ;
5. que c'est encore vrai quand chaque fait sert au plus deux fois ;
6. qu'avec deux niveaux et des preuves acquises, le maximum vaut 0, 1 ou 2 ;
7. l'exemple d'une même faute qui écarte la force majeure et la clause limitative : 3, 8, 11 et 16 renversements au plus pour k = 1 à 4, contre un plafond de 5, 10, 15 et 20.

## The Reversal Theorem — verification (English)

Verification scripts for the paper "The Reversal Theorem: how many times a trial can turn around" (G. J. Kadouno), published on Zenodo: https://doi.org/10.5281/zenodo.25160367

A legal rule is a tree of conditions and exceptions, where each exception is itself a rule. An unproven fact counts as absent (burden of proof). Let n be the number of facts, r the number of rules, d the number of rules defeated when every fact is proven, and g = 1 if the main rule prevails. If a proof stays acquired, the verdict can turn around at most 2d + g times. If each fact may change status at most k times, the maximum is (k − 1)n + 2d + g for odd k and (k − 2)n + 2r for even k. If each fact i has its own budget kᵢ, the maximum is 2 Σ ⌊(kᵢ − 1)/2⌋ + 2D + G: bottom-up, a rule is fragile if one of its conditions has an even budget or one of its exceptions is not fragile; D is the number of fragile rules, and G = 1 if the main rule is not fragile, 0 otherwise. These maxima are always reached, including in the natural order of the trial.

- `Verifications_theoreme_renversements.py [max_number_of_facts]` checks the case where proof stays acquired (k = 1).
- `Verifications_preuves_perdues.py` checks the general formula for k from 1 to 8 by exhaustive exploration of all trials, the rule-by-rule computation of the proof, and the two examples of the paper.
- `Renversements_budgets_individuels.py` states and proves the formula with a separate budget for each fact, and checks it by exhaustive exploration. Published on Zenodo: https://doi.org/10.5281/zenodo.25756002
- `Renversements_faits_partages.py` covers facts shared by several rules: the no-sharing formula becomes an upper bound, an exact method works when few facts are shared, and no fast general method exists unless P = NP, even when each fact appears at most twice in a three-level rule. Proofs are in `Renversements_faits_partages.pdf`.

All scripts use Python 3 and the standard library only.

## Citer / Cite

Kadouno, G. J. Le théorème des renversements : combien de fois un procès peut se retourner. Zenodo. https://doi.org/10.5281/zenodo.25160367

Kadouno, G. J. Le théorème des renversements : un budget propre à chaque fait. Logiciel, version 1.0. Zenodo. https://doi.org/10.5281/zenodo.25756002

## Licence

Les scripts sont sous licence MIT (voir le fichier LICENSE) : usage libre, y compris commercial, à condition de conserver la mention de l'auteur et de la licence. L'article est sous licence CC BY 4.0 (Zenodo).

The scripts are released under the MIT License (see LICENSE). The paper is released under CC BY 4.0 (Zenodo).
