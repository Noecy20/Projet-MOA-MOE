DROP VIEW IF EXISTS vw_student_features;
CREATE VIEW vw_student_features AS
SELECT
    student_id,
    nom,
    prenom,
    filiere,
    niveau,
    age,
    taux_presence_pct,
    moyenne_generale_20,
    retard_paiement_jours,
    connexions_lms_30j,
    devoirs_non_rendus_30j,
    incidents_disciplinaires,
    demandes_soutien_30j,
    redoublement,
    variation_notes_points,
    visites_bibliotheque_30j,
    bourse_en_retard,
    CASE WHEN taux_presence_pct < 75 THEN 1 ELSE 0 END AS flag_presence,
    CASE WHEN moyenne_generale_20 < 10 THEN 1 ELSE 0 END AS flag_moyenne,
    CASE WHEN retard_paiement_jours > 30 THEN 1 ELSE 0 END AS flag_paiement,
    CASE WHEN devoirs_non_rendus_30j >= 2 THEN 1 ELSE 0 END AS flag_devoirs,
    CASE WHEN connexions_lms_30j < 6 THEN 1 ELSE 0 END AS flag_lms
FROM students_raw;

DROP VIEW IF EXISTS vw_risk_candidates;
CREATE VIEW vw_risk_candidates AS
SELECT
    *,
    (flag_presence + flag_moyenne + flag_paiement + flag_devoirs + flag_lms + redoublement + bourse_en_retard) AS score_regle
FROM vw_student_features
WHERE (flag_presence + flag_moyenne + flag_paiement + flag_devoirs + flag_lms + redoublement + bourse_en_retard) >= 2;

DROP VIEW IF EXISTS vw_dashboard_filiere;
CREATE VIEW vw_dashboard_filiere AS
SELECT
    filiere,
    COUNT(*) AS nb_etudiants,
    ROUND(AVG(COALESCE(score_risque_pct, 0)), 2) AS score_moyen_pct,
    SUM(CASE WHEN COALESCE(score_risque_pct, 0) >= 65 THEN 1 ELSE 0 END) AS nb_alerte_elevee,
    ROUND(AVG(taux_presence_pct), 1) AS presence_moyenne,
    ROUND(AVG(moyenne_generale_20), 2) AS moyenne_generale
FROM students_raw
GROUP BY filiere;
