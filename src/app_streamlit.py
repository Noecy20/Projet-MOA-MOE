from pathlib import Path
import pandas as pd
import streamlit as st
from utils_scoring import REQUIRED, FEATURES, load_reference_model, score_dataframe

st.set_page_config(page_title='IUA - Détection précoce des étudiants à risque', layout='wide')
st.title('IUA - Détection précoce des étudiants à risque')
st.caption('Prototype pédagogique MOA/MOE - scoring, explications simples et vue par filière')

base_dir = Path(__file__).resolve().parent
sample_path = (base_dir.parent / 'data' / 'etudiants_synthetiques.csv').resolve()

@st.cache_resource
def get_model():
    return load_reference_model(base_dir)

model = get_model()
uploaded = st.file_uploader('Importer un CSV étudiant (sinon le fichier de démonstration est utilisé)', type=['csv'])
threshold = st.slider('Seuil d’alerte élevée (%)', min_value=40, max_value=90, value=65, step=5)

if uploaded is not None:
    df = pd.read_csv(uploaded)
else:
    df = pd.read_csv(sample_path)

missing = [c for c in REQUIRED if c not in df.columns]
if missing:
    st.error('Colonnes manquantes: ' + ', '.join(missing))
    st.stop()

scored = score_dataframe(df, model)
scored['alerte_personnalisee'] = scored['score_risque_pct'] >= threshold

col1, col2, col3, col4 = st.columns(4)
col1.metric('Étudiants scorés', len(scored))
col2.metric('Alerte élevée', int(scored['alerte_personnalisee'].sum()))
col3.metric('Score moyen', f"{scored['score_risque_pct'].mean():.1f}%")
col4.metric('Filière la plus exposée', scored.groupby('filiere')['score_risque'].mean().sort_values(ascending=False).index[0])

st.subheader('Étudiants prioritaires')
priority = scored[scored['alerte_personnalisee']].copy()
if priority.empty:
    st.info('Aucun étudiant ne dépasse le seuil choisi.')
else:
    st.dataframe(priority[['student_id','nom','prenom','filiere','niveau','score_risque_pct','variables_explicatives']].head(50), use_container_width=True)

st.subheader('Vue par filière')
by_filiere = scored.groupby('filiere').agg(
    score_moyen_pct=('score_risque_pct','mean'),
    etudiants=('student_id','count'),
    alertes=('alerte_personnalisee','sum')
).reset_index().sort_values('score_moyen_pct', ascending=False)
st.bar_chart(by_filiere.set_index('filiere')['score_moyen_pct'])
st.dataframe(by_filiere, use_container_width=True)

st.subheader('Répartition des niveaux d’alerte')
level_counts = scored['niveau_alerte'].astype(str).value_counts().reindex(['Faible','Moyen','Élevé']).fillna(0)
st.bar_chart(level_counts)

st.subheader('Téléchargement')
st.download_button(
    'Télécharger le CSV scoré',
    data=scored.to_csv(index=False).encode('utf-8-sig'),
    file_name='iua_scoring_resultats.csv',
    mime='text/csv'
)
