import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

st.set_page_config(
    page_title="PrixMarché-Ydé INF232",
    page_icon="🛒",
    layout="wide"
)

st.title("PrixMarché-Ydé 🛒")
st.subheader("Collecte & Analyse des prix des denrées à Yaoundé - INF232 EC2")

DATA_FILE = "prix_marche.csv"
COLUMNS = ["Date", "Marche", "Produit", "Prix_FCFA", "Unite", "Qualite", "Vendeur"]
st.header("1. Enregistrer un prix du marché")

with st.form("form_prix", clear_on_submit=True):
    col1, col2 = st.columns(2)

    with col1:
        marche = st.selectbox("Marché*", ["Mokolo", "Mvog-Mbi", "Central", "Nkolbisson", "Melen", "Essos", "Autre"])
        produit = st.text_input("Produit*", placeholder="Ex: Tomate, Riz, Plantain")
        prix = st.number_input("Prix en FCFA*", 50, 50000, 500, 50)

    with col2:
        unite = st.selectbox("Unité*", ["Tas", "Kg", "Litre", "Seau", "Sac 50kg", "Unité"])
        qualite = st.radio("Qualité*", ["1er choix", "2e choix", "Moyenne"])
        vendeur = st.selectbox("Type vendeur", ["Grossiste", "Détaillant", "Producteur"])

    submit = st.form_submit_button("Enregistrer le prix 💾")

    if submit:
        if not produit:
            st.error("Entre au moins le nom du produit")
        else:
            new_data = pd.DataFrame([[
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                marche, produit, prix, unite, qualite, vendeur
            ]], columns=COLUMNS)

            if not os.path.exists(DATA_FILE):
                new_data.to_csv(DATA_FILE, index=False)
            else:
                new_data.to_csv(DATA_FILE, mode='a', header=False, index=False)

            st.success(f"Prix de {produit} à {marche} enregistré : {prix} FCFA")
            st.balloons()


st.header("2. Analyse descriptive des prix collectés")

try:
    df = pd.read_csv(DATA_FILE)

    if df.empty:
        st.info("Aucune donnée. Commence à enregistrer les prix du marché!")
    else:
        st.write(f"**{len(df)} prix collectés au total**")

        tab1, tab2, tab3 = st.tabs(["📊 Stats clés", "📈 Graphiques", "📋 Données"])

        with tab1:
            st.subheader("Indicateurs globaux")
            col1, col2, col3 = st.columns(3)
            col1.metric("Prix moyen global", f"{df['Prix_FCFA'].mean():.0f} FCFA")
            col2.metric("Produit le + suivi", df['Produit'].mode()[0])
            col3.metric("Marché le - cher", df.groupby('Marche')['Prix_FCFA'].mean().idxmin())

            st.subheader("Statistiques descriptives des prix")
            st.dataframe(df['Prix_FCFA'].describe().to_frame().T.round(1))

            st.subheader("Prix moyen par produit")
            st.dataframe(df.groupby('Produit')['Prix_FCFA'].agg(['mean', 'min', 'max', 'count']).round(0))

        with tab2:
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Prix moyen par marché**")
                fig1, ax1 = plt.subplots()
                sns.barplot(data=df, x="Marche", y="Prix_FCFA", ax=ax1, estimator='mean', errorbar=None)
                ax1.tick_params(axis='x', rotation=45)
                ax1.set_xlabel("")
                st.pyplot(fig1)

                st.write("**Répartition par qualité**")
                fig3, ax3 = plt.subplots()
                df['Qualite'].value_counts().plot.pie(autopct='%1.1f%%', ax=ax3)
                ax3.set_ylabel('')
                st.pyplot(fig3)

            with col2:
                st.write("**Distribution des prix**")
                fig2, ax2 = plt.subplots()
                sns.histplot(df["Prix_FCFA"], bins=20, kde=True, ax=ax2)
                ax2.set_xlabel("Prix en FCFA")
                st.pyplot(fig2)

                st.write("**Top 5 produits les + chers en moyenne**")
                fig4, ax4 = plt.subplots()
                df.groupby('Produit')['Prix_FCFA'].mean().nlargest(5).plot(kind='barh', ax=ax4)
                st.pyplot(fig4)

        with tab3:
            st.dataframe(df.tail(15).sort_values("Date", ascending=False), use_container_width=True)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("Télécharger CSV", csv, "prix_marche_yde.csv", "text/csv")

except FileNotFoundError:
    st.info("En attente des premiers prix. Remplis le formulaire!")
except Exception as e:
    st.error(f"Erreur : {e}")

st.markdown("---")
st.caption("TP INF232 EC2 - Python + Streamlit + Pandas")
