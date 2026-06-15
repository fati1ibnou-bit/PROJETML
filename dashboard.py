import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# =========================
# CONFIGURATION
# =========================
st.set_page_config(
    page_title="PharmaAI - Tableau de bord",
    page_icon="💊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# =========================
# TITRE
# =========================
st.title("💊 Système intelligent de gestion des médicaments")
st.markdown("Analyse des ventes et recommandations de réapprovisionnement basées sur l'intelligence artificielle")
st.markdown("---")

# =========================
# CHARGEMENT MÉDICAMENTS
# =========================
meds = requests.get(f"{API_URL}/medications").json()

if isinstance(meds, dict) and "detail" in meds:
    st.error("Erreur API : " + meds["detail"])
    st.stop()

# mapping propre
med_dict = {m["name"]: m["id"] for m in meds}

# =========================
# SIDEBAR
# =========================
st.sidebar.header("📌 Sélection du médicament")

selected_med = st.sidebar.selectbox(
    "Choisir un médicament",
    list(med_dict.keys())
)

medication_id = med_dict[selected_med]

# =========================
# BOUTON ANALYSE
# =========================
if st.sidebar.button("Lancer l'analyse"):

    response = requests.post(
        f"{API_URL}/recommend",
        json={"medication_id": medication_id}
    )

    data = response.json()

    # =========================
    # TITRE MÉDICAMENT
    # =========================
    st.subheader(f"Analyse du médicament : {data['medication_name']}")

    # =========================
    # INDICATEURS CLÉS
    # =========================
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Demande prévue", f"{round(data['predicted_demand'], 2)} unités")
    col2.metric("Stock actuel", f"{data['current_stock']} unités")
    col3.metric("Stock minimum", f"{data['min_stock_level']} unités")
    col4.metric("Priorité", data["priority_level"])

    st.markdown("---")

    # =========================
    # STATUT
    # =========================
    status = data["recommendation_status"]

    if status == "CRITIQUE":
        st.error("🚨 Situation critique : réapprovisionnement urgent")
    elif status == "ATTENTION":
        st.warning("⚠️ Attention : stock en diminution")
    else:
        st.success("✅ Situation normale : stock suffisant")

    # =========================
    # GRAPHIQUE 1 : STOCK VS DEMANDE
    # =========================
    st.subheader("Comparaison entre stock et demande prévue")

    df1 = pd.DataFrame({
        "Indicateur": ["Stock disponible", "Demande prévue"],
        "Quantité": [data["current_stock"], data["predicted_demand"]]
    })

    fig1 = px.bar(df1, x="Indicateur", y="Quantité", text="Quantité")
    st.plotly_chart(fig1, use_container_width=True)

    # =========================
    # GRAPHIQUE 2 : STOCK RESTANT
    # =========================
    st.subheader("Projection du stock restant")

    df2 = pd.DataFrame({
        "État": ["Stock initial", "Stock estimé restant"],
        "Valeur": [data["current_stock"], data["estimated_remaining_stock"]]
    })

    fig2 = px.line(df2, x="État", y="Valeur", markers=True)
    st.plotly_chart(fig2, use_container_width=True)

    # =========================
    # DÉTAILS TECHNIQUES (option prof)
    # =========================
    with st.expander("Détails techniques de l'IA"):
        st.json(data)

# =========================
# FOOTER
# =========================
st.markdown("---")
st.markdown("Projet intelligent de gestion pharmaceutique - IA & Machine Learning")