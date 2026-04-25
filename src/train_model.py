from pathlib import Path
import argparse
import json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score
import joblib
from utils_scoring import FEATURES, score_dataframe


def build_pipeline(num_cols, cat_cols):
    preprocessor = ColumnTransformer([
        ('num', Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())]), num_cols),
        ('cat', Pipeline([('imputer', SimpleImputer(strategy='most_frequent')), ('onehot', OneHotEncoder(handle_unknown='ignore'))]), cat_cols),
    ])
    return Pipeline([
        ('preprocessor', preprocessor),
        ('clf', LogisticRegression(max_iter=2000, class_weight='balanced', solver='liblinear')),
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='../data/etudiants_synthetiques.csv')
    parser.add_argument('--model-out', default='modele_risque.joblib')
    parser.add_argument('--scored-out', default='../data/scoring_resultats_exemple.csv')
    parser.add_argument('--metrics-out', default='model_metrics.json')
    args = parser.parse_args()

    base = Path(__file__).resolve().parent
    df = pd.read_csv((base / args.input).resolve() if not Path(args.input).is_absolute() else args.input)
    X = df[FEATURES]
    y = df['risque_abandon']
    cat_cols = ['filiere', 'niveau']
    num_cols = [c for c in FEATURES if c not in cat_cols]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    model = build_pipeline(num_cols, cat_cols)
    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    metrics = {
        'auc': round(float(roc_auc_score(y_test, proba)), 4),
        'accuracy': round(float(accuracy_score(y_test, pred)), 4),
        'precision': round(float(precision_score(y_test, pred, zero_division=0)), 4),
        'recall': round(float(recall_score(y_test, pred, zero_division=0)), 4),
        'f1': round(float(f1_score(y_test, pred, zero_division=0)), 4),
    }

    score_dataframe(df, model).to_csv((base / args.scored_out).resolve() if not Path(args.scored_out).is_absolute() else args.scored_out, index=False, encoding='utf-8-sig')
    joblib.dump(model, (base / args.model_out).resolve() if not Path(args.model_out).is_absolute() else args.model_out)
    with open((base / args.metrics_out).resolve() if not Path(args.metrics_out).is_absolute() else args.metrics_out, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
