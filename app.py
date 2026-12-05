"""Auto-évaluation cybersécurité d'un site industriel. Lancement : streamlit run app.py"""
import random
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from scoring import CHOIX, evaluer, plan_action, score_global, scores_par_domaine

st.set_page_config(page_title="Auto-évaluation NIS2 · site industriel", layout="wide")
questions = pd.read_csv(Path(__file__).parent / "questions.csv")


def pct(x: float) -> str:
    return f"{x * 100:.0f} %"


def exemple():
    hasard = random.Random(7)  # graine fixe : la démonstration donne toujours le même résultat
    for i in questions.index:
        st.session_state[f"q{i}"] = hasard.choices(CHOIX, weights=[4, 3, 3, 1])[0]


st.title("Auto-évaluation cybersécurité d'un site industriel")
st.caption("Trente questions sur les dix familles de mesures de l'article 21 de la directive NIS2 "
           "(UE 2022/2555), formulées pour une usine. Outil de préparation : il ne remplace ni un audit "
           "ni la lecture des textes.")
st.button("Remplir avec un exemple", on_click=exemple)

reponses = {}
for domaine, bloc in questions.groupby("domaine", sort=False):
    with st.expander(f"{domaine} ({bloc['reference'].iloc[0]})"):
        for i, ligne in bloc.iterrows():
            reponses[i] = st.radio(ligne["question"], CHOIX, index=None, horizontal=True, key=f"q{i}")

q = evaluer(questions, reponses)
repondues = int(q["reponse"].notna().sum())
st.progress(repondues / len(q), text=f"{repondues} réponses sur {len(q)}")
total = score_global(q)
if total is None:
    st.info("Répondez à au moins une question pour voir le score et le plan d'action.")
    st.stop()

st.header("Résultat")
actions = plan_action(q)
c1, c2, c3 = st.columns(3)
c1.metric("Score de maturité", pct(total))
c2.metric("Actions à mener", len(actions))
c3.metric("Actions de priorité maximale", int((actions["priorite"] == actions["priorite"].max()).sum())
          if len(actions) else 0)

par_domaine = scores_par_domaine(q)
fig = px.bar(par_domaine, orientation="h", title="Score par famille de mesures",
             labels={"value": "Score", "domaine": ""})
fig.update_layout(showlegend=False, yaxis={"autorange": "reversed"})
fig.update_xaxes(tickformat=".0%", range=[0, 1])
st.plotly_chart(fig, width="stretch")

st.header("Plan d'action")
st.write("Priorité = poids de la question × écart à « Oui ». Les actions du haut réduisent le plus le risque.")
st.dataframe(actions, hide_index=True)
st.download_button("Télécharger le plan d'action (CSV)", actions.to_csv(index=False).encode("utf-8-sig"),
                   "plan_action_nis2.csv", "text/csv")
