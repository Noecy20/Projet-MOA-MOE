# Kit d'implémentation - IUA détection précoce des étudiants à risque

## Contenu principal
- 01_Kit_Implementation_IUA_Detection_Risque.docx : dossier complet MOA/MOE, architecture, plan d'exécution et mode opératoire.
- 02_Referentiel_MOA_MOE_IUA.xlsx : référentiel métier, dictionnaire, synthèse par filière, tests UAT.
- data/ : jeux de données CSV prêts à l'emploi.
- src/ : scripts Python de scoring, application Streamlit et chargement SQLite.
- sql/ : schéma, vues métier et requêtes de pilotage.
- notebooks/iua_scoring_colab.ipynb : notebook prêt pour Google Colab.

## Démarrage rapide local
```bash
cd kit_iua_detection_risque
python -m pip install -r requirements.txt
cd src
python train_model.py
streamlit run app_streamlit.py
```

## Démarrage rapide Google Colab
1. Ouvrir Google Colab.
2. Importer `notebooks/iua_scoring_colab.ipynb`.
3. Importer `data/etudiants_synthetiques.csv` dans la session.
4. Exécuter toutes les cellules.
5. Télécharger le fichier scoré produit.

## Démarrage rapide Google Sheets
1. Importer `data/etudiants_synthetiques.csv` via **Fichier > Importer**.
2. Importer aussi `data/variables_metier.csv` et `data/tests_uat.csv` dans des onglets séparés.
3. Utiliser les filtres sur la colonne `niveau_alerte` ou `score_risque_pct`.

## Démarrage rapide Streamlit Community Cloud
1. Pousser tout le dossier dans un dépôt GitHub.
2. Déployer l'entrée `src/app_streamlit.py`.
3. Conserver `requirements.txt` à la racine et `.streamlit/config.toml` dans le dépôt.

## Modèle
- Type : régression logistique équilibrée.
- Variables principales : présence, moyenne, LMS, devoirs non rendus, paiement, redoublement, tendance des notes.
- Sorties : score de risque, niveau d'alerte, explications simples.

## Règles de succès
- 100% des lignes scorées.
- Complétude minimale des variables obligatoires : 98%.
- Seuil d'alerte élevée recommandé : 65%.
