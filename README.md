# Auto-évaluation cybersécurité d'un site industriel (NIS2)

[![tests](https://github.com/clariandns/nis2-autoevaluation/actions/workflows/tests.yml/badge.svg)](https://github.com/clariandns/nis2-autoevaluation/actions/workflows/tests.yml)

![Le résultat : score de maturité global et score par famille de mesures](docs/capture.jpg)

La directive NIS2 (UE 2022/2555) impose dix familles de mesures de gestion des risques à des milliers d'entreprises industrielles. Ce projet transforme ces dix familles en trente questions concrètes pour une usine, calcule un score de maturité par famille et produit un plan d'action classé par priorité.

C'est un outil de préparation : il aide à savoir par où commencer. Il ne remplace ni un audit ni la lecture des textes.

## Ce que fait l'application

1. On répond aux trente questions par « Oui », « Partiel », « Non » ou « Non applicable ».
2. L'application affiche le score global et le score de chaque famille de mesures.
3. Elle liste les actions à mener, la plus prioritaire d'abord, et permet de télécharger ce plan en CSV.

Un bouton remplit le questionnaire avec un exemple pour voir le résultat tout de suite.

## Les règles de calcul

- « Oui » vaut 1, « Partiel » 0,5, « Non » 0. « Non applicable » et les questions sans réponse sortent du calcul.
- Chaque question a un poids de 1 à 3. Le score est la moyenne des notes pondérée par ces poids.
- Priorité d'une action = poids de la question × écart à « Oui ». Un « Non » sur une question de poids 3 passe en tête du plan.

## Un questionnaire séparé du code

Les questions, leur poids, leur référence à l'article 21 et l'action associée sont dans `questions.csv`. Un responsable conformité peut corriger une formulation ou un poids sans toucher au code, et chaque changement reste visible dans l'historique du dépôt.

Les questions sont formulées pour un site industriel : sauvegarde des programmes d'automates, télémaintenance des intégrateurs, séparation des réseaux industriel et bureautique, clés USB sur les postes de production.

## Lancer le projet

Avec [uv](https://docs.astral.sh/uv/) :

```bash
uv run streamlit run app.py
```

```bash
uv run pytest
```

## Fichiers

| Fichier | Rôle |
|---|---|
| `questions.csv` | Les trente questions, leur poids, leur référence et l'action associée |
| `scoring.py` | Calcul des scores et du plan d'action |
| `app.py` | Application Streamlit |
| `test_scoring.py` | Tests : score vérifié à la main, tri du plan, couverture des dix mesures, lancement de l'application |

## Limites

- Les dix familles de mesures (article 21, paragraphe 2, points a à j), le délai d'alerte de 24 heures (article 23) et la formation des dirigeants (article 20) ont été vérifiés sur le texte français publié sur EUR-Lex le 5 décembre 2026.
- La formulation des trente questions et leurs poids sont ma lecture de ces mesures pour une usine. Ils n'ont pas été validés par un juriste ni par un auditeur.
- La directive s'applique à travers la loi de chaque pays : les obligations précises d'une entreprise dépendent de sa transposition nationale.
- Les réponses ne sont pas enregistrées : elles disparaissent quand on ferme la page.

Python 3.13, pandas 3.1, Streamlit 1.68, Plotly 7.2.
