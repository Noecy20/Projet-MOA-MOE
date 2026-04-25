from pathlib import Path
import argparse
import sqlite3
import pandas as pd


def execute_sql(conn, path):
    with open(path, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', default='../data/etudiants_synthetiques.csv')
    parser.add_argument('--db', default='../data/iua_risque.db')
    args = parser.parse_args()

    base = Path(__file__).resolve().parent
    csv_path = (base / args.csv).resolve() if not Path(args.csv).is_absolute() else Path(args.csv)
    db_path = (base / args.db).resolve() if not Path(args.db).is_absolute() else Path(args.db)
    df = pd.read_csv(csv_path)
    conn = sqlite3.connect(db_path)
    df.to_sql('students_raw', conn, if_exists='replace', index=False)
    execute_sql(conn, base.parent / 'sql' / '02_views_features.sql')
    execute_sql(conn, base.parent / 'sql' / '03_reporting_queries.sql')
    print(f'Base SQLite créée: {db_path}')
    print(pd.read_sql_query('SELECT * FROM vw_dashboard_filiere ORDER BY score_moyen_pct DESC', conn))
    conn.close()


if __name__ == '__main__':
    main()
