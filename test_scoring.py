from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from scoring import evaluer, plan_action, score_global, scores_par_domaine

ICI = Path(__file__).parent
QUESTIONS = pd.DataFrame({
    "domaine": ["A", "A", "B", "B"], "reference": ["a", "a", "b", "b"],
    "question": ["q0", "q1", "q2", "q3"], "poids": [3, 1, 2, 2], "action": ["a0", "a1", "a2", "a3"],
})


def test_score_pondere_calcule_a_la_main():
    q = evaluer(QUESTIONS, {0: "Non", 1: "Oui", 2: "Partiel", 3: "Oui"})
    assert score_global(q) == pytest.approx((0 + 1 + 1 + 2) / 8)
    assert scores_par_domaine(q).to_dict() == pytest.approx({"A": 0.25, "B": 0.75})


def test_non_applicable_et_sans_reponse_ne_comptent_pas():
    q = evaluer(QUESTIONS, {0: "Oui", 1: "Non applicable", 2: None})
    assert score_global(q) == 1
    assert list(scores_par_domaine(q).index) == ["A"]


def test_sans_reponse_pas_de_score():
    assert score_global(evaluer(QUESTIONS, {})) is None


def test_plan_d_action_trie_par_priorite():
    plan = plan_action(evaluer(QUESTIONS, {0: "Non", 1: "Non", 2: "Partiel", 3: "Oui"}))
    assert plan["action"].tolist() == ["a0", "a1", "a2"]  # priorités 3, 1, 1 : l'ordre du fichier départage
    assert plan["priorite"].tolist() == [3, 1, 1]


def test_le_questionnaire_couvre_les_dix_mesures():
    q = pd.read_csv(ICI / "questions.csv")
    assert q["reference"].nunique() == 10
    assert q.notna().all().all()
    assert q["poids"].between(1, 3).all()


def test_l_application_se_lance_et_calcule_l_exemple():
    app = AppTest.from_file(str(ICI / "app.py")).run(timeout=60)
    assert not app.exception and not app.metric
    app.button[0].click().run(timeout=60)
    assert not app.exception
    assert app.metric[0].label == "Score de maturité"
