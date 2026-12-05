"""Score de maturité et plan d'action à partir des réponses au questionnaire."""
import pandas as pd

CHOIX = ["Oui", "Partiel", "Non", "Non applicable"]
NOTES = {"Oui": 1.0, "Partiel": 0.5, "Non": 0.0}  # « Non applicable » et sans réponse : hors calcul


def evaluer(questions: pd.DataFrame, reponses: dict[int, str | None]) -> pd.DataFrame:
    """Ajoute à chaque question sa réponse et sa note (vide si elle ne compte pas)."""
    q = questions.copy()
    q["reponse"] = q.index.map(reponses.get)
    q["note"] = q["reponse"].map(NOTES)
    return q


def score_global(q: pd.DataFrame) -> float | None:
    """Moyenne des notes pondérée par le poids des questions, ou None si rien n'est évalué."""
    e = q.dropna(subset="note")
    return float((e["note"] * e["poids"]).sum() / e["poids"].sum()) if len(e) else None


def scores_par_domaine(q: pd.DataFrame) -> pd.Series:
    e = q.dropna(subset="note")
    points = (e["note"] * e["poids"]).groupby(e["domaine"], sort=False).sum()
    return (points / e["poids"].groupby(e["domaine"], sort=False).sum()).rename("score")


def plan_action(q: pd.DataFrame) -> pd.DataFrame:
    """Les actions des questions non satisfaites, la plus prioritaire d'abord.

    Priorité = poids de la question x écart à « Oui » : un « Non » sur une question de poids 3 passe en tête.
    """
    e = q[q["note"] < 1].copy()
    e["priorite"] = e["poids"] * (1 - e["note"])
    e = e.sort_values("priorite", ascending=False, kind="stable")
    return e[["priorite", "domaine", "reference", "action", "reponse"]].reset_index(drop=True)
