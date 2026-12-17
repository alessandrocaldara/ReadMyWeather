import streamlit as st
import requests
import pandas as pd

#url de l'api flask
API_URL = "http://127.0.0.1:5000"

#map pour faire le lien entre code et nom complet
CANTONS_MAP = {
    "AG": "Argovie", "AI": "Appenzell Rhodes-Intérieures", "AR": "Appenzell Rhodes-Extérieures",
    "BE": "Berne", "BL": "Bâle-Campagne", "BS": "Bâle-Ville", "FR": "Fribourg", "GE": "Genève",
    "GL": "Glaris", "GR": "Grisons", "JU": "Jura", "LU": "Lucerne", "NE": "Neuchâtel",
    "NW": "Nidwald", "OW": "Obwald", "SG": "Saint-Gall", "SH": "Schaffhouse", "SO": "Soleure",
    "SZ": "Schwyz", "TG": "Thurgovie", "TI": "Tessin", "UR": "Uri", "VD": "Vaud",
    "VS": "Valais", "ZG": "Zoug", "ZH": "Zurich"
}
#images des chefs-lieux pour le background
CANTON_IMAGES = {
    "GE": "https://images.pexels.com/photos/11277767/pexels-photo-11277767.jpeg?_gl=1", #geneve
    "VD": "https://images.pexels.com/photos/12956558/pexels-photo-12956558.jpeg?_gl=1", #lausanne
    "ZH": "https://images.pexels.com/photos/735775/pexels-photo-735775.jpeg?_gl=1", #zurich
    "VS": "https://images.pexels.com/photos/30785207/pexels-photo-30785207.jpeg?_gl=1", #sion/alpes
    "BE": "https://images.pexels.com/photos/2399391/pexels-photo-2399391.jpeg?_gl=1", #berne
    "BS": "https://images.pexels.com/photos/20495253/pexels-photo-20495253.jpeg?_gl=1", #bale
    "LU": "https://images.pexels.com/photos/27910257/pexels-photo-27910257.jpeg?_gl=1", #lucerne
    "TI": "https://images.pexels.com/photos/1105840/pexels-photo-1105840.jpeg?_gl=1", #lugano/tessin
    #fallback pour les autres cantons (ici le matterhorn de nuit)
    "DEFAULT": "https://images.pexels.com/photos/5366526/pexels-photo-5366526.jpeg?_gl=1"
}


def set_background(url):
    # hack css corrige : on applique le filtre directement sur le pseudo-element qui porte l image
    st.markdown(
        f"""
        <style>
        /* on vire le fond blanc par defaut */
        .stApp {{
            background: transparent;
        }}

        /* creation du calque d arriere plan */
        [data-testid="stAppViewContainer"]::before {{
            content: "";
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;

            /* l image */
            background-image: url("{url}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;

            /* les effets : flou + sombre */
            /* brightness < 100% assombrit, blur floute */
            filter: blur(6px) brightness(0.7);

            /* petite astuce : on zoome un peu pour eviter les bords blancs moches causes par le flou */
            transform: scale(1.1);

            /* on le met tout au fond */
            z-index: -1;
        }}

        /* le header transparent */
        [data-testid="stHeader"] {{
            background-color: rgba(0,0,0,0);
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
st.set_page_config(
    page_title="ReadMyWeather Dashboard",
    page_icon="🌤",
    layout="wide"
)

st.title("ReadMyWeather - Dashboard API")
try: #debut check de connection
    response = requests.get(f"{API_URL}/", timeout=2) #api en vie?
    if response.status_code == 200:
        st.sidebar.success("API Connectée")
    else:
        st.sidebar.error(f"Erreur API: Status {response.status_code}")
except requests.exceptions.ConnectionError:
    st.sidebar.error("API hors ligne.")
    st.error(
        """
        **Impossible de contacter l'API.**

        Assurez-vous d'avoir lancé le fichier Flask dans un autre terminal :
        `python api_weather.py`
        """
    )
    st.stop()  #api est down
st.sidebar.markdown("### Navigation")
page = st.sidebar.radio(
    "Choisir une vue :",
    [
        "Accueil & Recherche Locale",
        "Données Brutes",
        "Alertes Vent (Filtre)",
        "Moyennes Canton (Agrégateur)",
        "Indice Confort (Transformateur)",
        "Recherche Avancée"
    ]
)
st.sidebar.markdown("---")
st.sidebar.info("TP3 Mashup - Option 2\n\nCe dashboard consomme l'API Flask locale.")

if page == "Accueil & Recherche Locale":
    st.header("Météo Locale")
    st.subheader("Sélectionnez votre région")

    # la liste du menu deroulant avec les noms propres
    canton_options = [f"{k} - {v}" for k, v in CANTONS_MAP.items()]

    col_search, _ = st.columns([2, 2])
    with col_search:
        # champ de selection simple pour user
        selection = st.selectbox("Veuillez indiquer votre canton :", [""] + canton_options, index=0)

    if selection:
        # recup juste les deux lettres de l'id
        selected_code = selection.split(" - ")[0]

        # changement du background ici
        # on regarde si on a une image specifique, sinon image par defaut
        bg_url = CANTON_IMAGES.get(selected_code, CANTON_IMAGES["DEFAULT"])
        set_background(bg_url)

        try:
            # on cherche dans l'api via la route post search
            resp = requests.post(f"{API_URL}/search", json={"canton": selected_code})
            if resp.status_code == 200:
                results = resp.json().get("results", [])

                if not results:
                    st.warning(f"Aucune station active n'a été trouvée pour le canton : {selected_code}.")
                else:
                    # on prend la premiere station de la liste pour le resume
                    main_station = results[0]

                    # on recupere les chiffres cles
                    temp = main_station.get('temperature', 0)
                    hum = main_station.get('humidite', 0)
                    precip = main_station.get('precipitations', 0)
                    vent = main_station.get('vent_kmh', 0)
                    dir_vent = main_station.get('direction_vent', 'N/A')
                    nom_station = main_station.get('nom', 'Station locale')

                    st.markdown(f"### Conditions actuelles : **{CANTONS_MAP[selected_code]}**")
                    st.caption(f"Données relevées par la station : {nom_station}")

                    # affichage propre des mesures
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Température", f"{temp} °C")
                    m2.metric("Humidité", f"{hum} %")
                    m3.metric("Précipitations", f"{precip} mm")
                    m4.metric("Vent", f"{vent} km/h", f"Dir: {dir_vent}")

                    st.divider()

                    # partie conseils intelligents selon les datas
                    st.subheader("Recommandations")

                    c1, c2 = st.columns(2)

                    with c1:
                        # check de la temperature pour les fringues
                        if temp < 10:
                            st.info(
                                "**Température basse.** Il est vivement recommandé de porter des vêtements chauds (manteau, écharpe).")
                        elif 10 <= temp < 20:
                            st.info("**Température fraîche.** Une tenue de mi-saison (veste ou pull) est conseillée.")
                        else:
                            st.info(
                                "**Température agréable.** Une tenue légère est adaptée aux conditions actuelles.")

                    with c2:
                        # check pluie et vent pour les accessoires
                        if float(precip) > 0:
                            st.error(
                                "☔ **Précipitations détectées.** Pensez à vous munir d'un parapluie pour vos déplacements.")
                        elif vent > 40:
                            st.warning("💨 **Vent soutenu.** Soyez vigilant face aux éventuelles rafales.")
                        else:
                            st.success("🌤 **Conditions calmes.** Le temps est propice aux activités extérieures.")

                    # on va chercher le ressenti via le transformateur de l api
                    resp_comfort = requests.get(f"{API_URL}/comfort")
                    if resp_comfort.status_code == 200:
                        comfort_list = resp_comfort.json().get("data", [])
                        this_comfort = next(
                            (item for item in comfort_list if item["station"] == main_station["station_abbr"]), None)
                        if this_comfort:
                            # on affiche l etat calcule par l api (froid, agreable, etc)
                            st.write(f"**Indice de confort thermique :** {this_comfort['ressenti']}")

            else:
                st.error("Une erreur est survenue lors de la récupération des données régionales.")
        except Exception as e:
            st.error(f"Échec de la connexion au serveur : {e}")
elif page == "Données Brutes":
    st.header("Données Brutes (MétéoSuisse)")
    st.markdown("Affichage de l'ensemble des données récupérées et parsées par l'API.")
    if st.button("Rafraîchir les données"):
        st.rerun()
    with st.spinner("Chargement..."):
        try:
            resp = requests.get(f"{API_URL}/raw")
            data = resp.json()
            #conversion en liste pour dataframe
            if isinstance(data, dict):
                df = pd.DataFrame(list(data.values())) #clés dans data_capteurs?
            else:
                df = pd.DataFrame(data)

            st.dataframe(df, use_container_width=True)
            st.caption(f"Total: {len(df)} stations")

        except Exception as e:
            st.error(f"Erreur lors de la récupération : {e}")

elif page == "Alertes Vent (Filtre)":
    st.header("Filtre : Alertes Vent")
    st.markdown("**Opérateur :** Filtre. Affiche uniquement les stations où le vent dépasse le seuil défini.")

    col1, col2 = st.columns([1, 3])
    with col1:
        seuil = st.slider("Seuil de vent (km/h)", 0, 150, 20)

    with st.spinner("Analyse en cours..."):
        resp = requests.get(f"{API_URL}/wind_alerts", params={"seuil": seuil})

        if resp.status_code == 200:
            res_json = resp.json()
            count = res_json["count"]

            col1.metric("Stations en alerte", count)

            if count > 0:
                df = pd.DataFrame(res_json["data"])

                display_cols = ["nom", "station", "vent_kmh", "message"]

                cols_to_show = [c for c in display_cols if c in df.columns]

                st.table(df[cols_to_show])
            else:
                st.info("Aucune station ne dépasse ce seuil actuellement.")
        else:
            st.error("Erreur serveur.")

elif page == "Moyennes Canton (Agrégateur)":
    st.header("Agrégateur : Moyennes par Canton")
    st.markdown("**Opérateur :** Agrégateur. Regroupe les stations par canton et calcule la moyenne des températures.")

    resp = requests.get(f"{API_URL}/canton_stats")

    if resp.status_code == 200:
        json_data = resp.json()
        data_dict = json_data.get("data", {})

        if data_dict:
            #prep pour graph
            df = pd.DataFrame(list(data_dict.items()), columns=["Canton", "Température Moyenne (°C)"])
            df = df.sort_values(by="Température Moyenne (°C)", ascending=False)

            #print graph
            st.bar_chart(df.set_index("Canton"))

            #print donnees
            with st.expander("Voir les données détaillées"):
                st.dataframe(df, use_container_width=True)
        else:
            st.warning("Aucune donnée de canton disponible.")
    else:
        st.error("Erreur lors de la récupération des statistiques.")

elif page == "Indice Confort (Transformateur)":
    st.header("Transformateur : Indice de Confort")
    st.markdown(
        "**Opérateur :** Transformateur. Crée une nouvelle donnée ('Ressenti') basée sur la Température et l'Humidité.")

    resp = requests.get(f"{API_URL}/comfort")
    if resp.status_code == 200:
        data = resp.json().get("data", [])
        if data:
            df = pd.DataFrame(data)

            col1, col2, col3 = st.columns(3)
            col1.metric("Stations analysées", len(df))
            col2.metric("Zones Froides", len(df[df['ressenti'] == 'Froid']))
            col3.metric("Zones Lourdes/Orageuses", len(df[df['ressenti'] == 'Lourd / Orageux']))

            st.divider()

            #filtre interactif
            all_states = df["ressenti"].unique().tolist() if "ressenti" in df.columns else []
            selected_states = st.multiselect("Filtrer par ressenti", all_states, default=all_states)

            if selected_states:
                filtered_df = df[df["ressenti"].isin(selected_states)]
                st.dataframe(filtered_df, use_container_width=True)
            else:
                st.info("Sélectionnez un état pour voir les données.")
        else:
            st.warning("Pas de données.")

elif page == "Recherche Avancée": #pour POST
    st.header("Recherche Avancée")
    st.markdown("Utilise une requête HTTP **POST** pour envoyer un JSON de critères complexes au serveur.")

    with st.form("search_form"):
        st.subheader("Critères de filtre")
        col1, col2 = st.columns(2)

        with col1:
            min_t = st.number_input("Température Min (°C)", value=-10.0, step=0.5)
        with col2:
            max_t = st.number_input("Température Max (°C)", value=40.0, step=0.5)

        canton_code = st.text_input("Code Canton (ex: VS, VD, GE) - Laisser vide pour tout", max_chars=2)

        submitted = st.form_submit_button("Rechercher")

        if submitted:
            #constru du payload json
            criteria = {
                "min_temp": min_t,
                "max_temp": max_t
            }
            if canton_code.strip():
                criteria["canton"] = canton_code.upper().strip()

            #req POST json
            try:
                with st.spinner("Envoi de la requête POST..."):
                    resp = requests.post(f"{API_URL}/search", json=criteria)

                if resp.status_code == 200:
                    results = resp.json()
                    count = results.get("count", 0)
                    matches = results.get("results", [])

                    st.success(f"Requête réussie ! {count} résultats trouvés.")

                    #infos debug du payload
                    with st.expander("Détails techniques (JSON envoyé)"):
                        st.json(criteria)

                    if count > 0:
                        st.dataframe(pd.DataFrame(matches), use_container_width=True)
                else:
                    st.error(f"Erreur API : {resp.text}")

            except Exception as e:
                st.error(f"Erreur de connexion : {e}")