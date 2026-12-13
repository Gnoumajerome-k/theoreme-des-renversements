# Le théorème des renversements — vérifications

Script de vérification de l'article « Le théorème des renversements : combien de fois un procès peut se retourner » (G. J. Kadouno, 2026).

Article et script publiés sur Zenodo : [doi.org/10.5281/zenodo.25160367](https://doi.org/10.5281/zenodo.25160367)

## Le résultat

Une règle juridique est vue comme un arbre : elle a des conditions et des exceptions, et chaque exception est elle-même une règle qui peut avoir ses propres exceptions. Un fait non prouvé compte comme absent (charge de la preuve). Les faits sont prouvés un par un, et le verdict peut changer à chaque preuve.

Soit d le nombre de règles écartées quand tous les faits sont prouvés. Le verdict peut se retourner au plus 2d + 1 fois si la règle principale l'emporte à la fin, et au plus 2d fois sinon. Ce maximum est toujours atteint.

## Utilisation

```
python3 Verifications_theoreme_renversements.py [nombre_max_de_faits]
```

Python 3, bibliothèque standard uniquement : rien à installer. Par défaut, 9 faits (quelques secondes). Avec 11 faits (52 641 formes d'arbre), quelques minutes.

## Ce que vérifie le script

1. Pour chaque forme d'arbre jusqu'au nombre de faits choisi, il parcourt tous les ordres de preuve possibles et compare le nombre maximal de renversements avec 2d + 1 ou 2d, et le nombre maximal de chutes du verdict avec d.
2. L'ordre de preuve utilisé dans la démonstration atteint bien ce maximum (formes jusqu'à 10 faits).
3. Chaque règle peut se réécrire avec exactement d négations : 2000 règles tirées au hasard, comparées sur toutes les combinaisons de faits.
4. L'exemple des articles 1231-1, 1351 et 1351-1 du Code civil, avec clause limitative et faute lourde : d = 3, 7 renversements, et la réécriture à 3 négations est équivalente sur les 2048 combinaisons de faits.

Résultat attendu avec 9 faits :

```
 1 faits :      1 formes, cumul 1/1 conformes
 2 faits :      2 formes, cumul 3/3 conformes
 3 faits :      5 formes, cumul 8/8 conformes
 4 faits :     13 formes, cumul 21/21 conformes
 5 faits :     37 formes, cumul 58/58 conformes
 6 faits :    108 formes, cumul 166/166 conformes
 7 faits :    332 formes, cumul 498/498 conformes
 8 faits :   1042 formes, cumul 1540/1540 conformes
 9 faits :   3360 formes, cumul 4900/4900 conformes
ordre naturel : 4900/4900 formes atteignent la borne
réécriture à d négations : 2000/2000 règles équivalentes
exemple 1351 : renversements max = 7 ; d = 3 ; réécriture à 3 négations équivalente
```

## The Reversal Theorem — verification (English)

Verification script for the paper "The Reversal Theorem: how many times a trial can turn around" (G. J. Kadouno, 2026), published on Zenodo: https://doi.org/10.5281/zenodo.25160367

A legal rule is a tree of conditions and exceptions, where each exception is itself a rule. An unproven fact counts as absent (burden of proof), and facts are proven one at a time. Let d be the number of rules defeated when every fact is proven. The verdict can turn around at most 2d + 1 times if the main rule prevails in the end, and at most 2d times otherwise; this maximum is always reached.

Run `python3 Verifications_theoreme_renversements.py [max_number_of_facts]` (Python 3, standard library only; 9 facts by default). The script checks the bound on every tree shape by exhaustive search over all proof orders, checks that the proof's natural order reaches it, checks the rewriting with exactly d negations on 2000 random rules, and checks the example of articles 1231-1, 1351 and 1351-1 of the French Civil Code (d = 3, 7 reversals).

## Auteur

G. J. Kadouno — ORCID 0009-0009-2051-0351 — gnjeromekadouno@gmail.com

## Citer / Cite

Kadouno, G. J. (2026). Le théorème des renversements : combien de fois un procès peut se retourner. Zenodo. https://doi.org/10.5281/zenodo.25160367

## Licence

Le script est sous licence MIT (voir le fichier LICENSE) : usage libre, y compris commercial, à condition de conserver la mention de l'auteur et de la licence. L'article est sous licence CC BY 4.0 (Zenodo).

The script is released under the MIT License (see LICENSE). The paper is released under CC BY 4.0 (Zenodo).
