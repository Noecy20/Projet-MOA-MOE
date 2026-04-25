from pathlib import Path
import pandas as pd
import joblib

FEATURES = [
    'filiere','niveau','age','taux_presence_pct','moyenne_generale_20','retard_paiement_jours',
    'connexions_lms_30j','devoirs_non_rendus_30j','incidents_disciplinaires',
    'demandes_soutien_30j','redoublement','variation_notes_points',
    'visites_bibliotheque_30j','bourse_en_retard'
]
REQUIRED = FEATURES + ['student_id','nom','prenom']


def load_reference_model(base_dir=None):
    base = Path(base_dir or Path(__file__).resolve().parent)
    return joblib.load(base / 'modele_risque.joblib')


def explain_record(row):
    reasons = []
    if row.get('taux_presence_pct', 100) < 75:
        reasons.append('Absentéisme élevé')
    if row.get('moyenne_generale_20', 20) < 10:
        reasons.append('Moyenne générale faible')
    if row.get('devoirs_non_rendus_30j', 0) >= 2:
        reasons.append('Devoirs non rendus')
    if row.get('connexions_lms_30j', 99) < 6:
        reasons.append('Activité LMS faible')
    if row.get('retard_paiement_jours', 0) > 30:
        reasons.append('Retard administratif/paiement')
    if row.get('redoublement', 0) == 1:
        reasons.append('Historique de redoublement')
    if row.get('variation_notes_points', 0) < -2:
        reasons.append('Baisse récente des notes')
    if row.get('bourse_en_retard', 0) == 1:
        reasons.append('Bourse non régularisée')
    if row.get('incidents_disciplinaires', 0) >= 1:
        reasons.append('Incidents disciplinaires')
    if not reasons:
        reasons.append('Profil stable à surveiller')
    return ' | '.join(reasons[:3])


def score_dataframe(df, model):
    scored = df.copy()
    scored['score_risque'] = model.predict_proba(scored[FEATURES])[:, 1]
    scored['score_risque_pct'] = (scored['score_risque'] * 100).round(1)
    scored['niveau_alerte'] = pd.cut(scored['score_risque'], bins=[-1, 0.35, 0.65, 1], labels=['Faible', 'Moyen', 'Élevé'])
    scored['variables_explicatives'] = scored.apply(explain_record, axis=1)
    return scored.sort_values(['score_risque', 'moyenne_generale_20'], ascending=[False, True]).reset_index(drop=True)
