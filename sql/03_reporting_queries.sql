-- Top 20 étudiants à risque selon le score ML
SELECT student_id, nom, prenom, filiere, niveau, ROUND(score_risque_pct, 1) AS score_risque_pct, variables_explicatives
FROM students_raw
ORDER BY score_risque_pct DESC, moyenne_generale_20 ASC
LIMIT 20;

-- Pilotage par filière
SELECT *
FROM vw_dashboard_filiere
ORDER BY score_moyen_pct DESC;

-- Cas à traiter rapidement (absences + notes + paiement)
SELECT student_id, nom, prenom, filiere, niveau, taux_presence_pct, moyenne_generale_20, retard_paiement_jours
FROM vw_student_features
WHERE flag_presence = 1 AND flag_moyenne = 1 AND flag_paiement = 1
ORDER BY retard_paiement_jours DESC;
