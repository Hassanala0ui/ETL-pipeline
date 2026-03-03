import petl
import requests
import datetime
import json
import decimal
import oracledb
import logging
import sys

# ── Configuration du logging ──────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# ── Paramètres ────────────────────────────────────────────────────────────────
API_URL     = "https://www.bankofcanada.ca/valet/observations/FXUSDCAD/json?start_date="
START_DATE  = "2020-01-01"
XLSX_FILE   = "Expenses.xlsx"
SHEET_NAME  = "Github"

DB_USER     = "etl_user"
DB_PASSWORD = "etl_password"
DB_DSN      = "localhost:1521/XEPDB1"


def extract_exchange_rates(url: str, start_date: str) -> petl.Table:
    """Extrait les taux de change USD/CAD depuis l'API Banque du Canada."""
    logger.info(f"Extraction des taux de change depuis {url + start_date}")
    res = requests.get(url + start_date, timeout=10)
    res.raise_for_status()

    data = json.loads(res.text)
    dates, rates = [], []

    for row in data["observations"]:
        dates.append(datetime.datetime.strptime(row["d"], "%Y-%m-%d"))
        rates.append(decimal.Decimal(row["FXUSDCAD"]["v"]))

    logger.info(f"{len(dates)} taux de change extraits.")
    return petl.fromcolumns([dates, rates], header=["date", "rate"])


def extract_expenses(filepath: str, sheet: str) -> petl.Table:
    """Extrait les dépenses depuis le fichier Excel."""
    logger.info(f"Extraction des dépenses depuis {filepath} (feuille: {sheet})")
    return petl.io.xlsx.fromxlsx(filepath, sheet=sheet)


def transform(exch_rates: petl.Table, expenses: petl.Table) -> petl.Table:
    """Jointure, nettoyage et conversion USD -> CAD."""
    logger.info("Transformation des données...")

    result = petl.outerjoin(exch_rates, expenses, key="date")
    result = petl.filldown(result, "rate")
    result = petl.select(result, lambda rec: rec.USD is not None)
    result = petl.convert(result, 'USD', lambda v: decimal.Decimal(str(v)))
    result = petl.addfield(
        result, "CAD", lambda rec: decimal.Decimal(str(rec.USD)) * rec.rate
    )

    logger.info(f"{petl.nrows(result)} lignes après transformation.")
    return result


def load(connection: oracledb.Connection, data: petl.Table) -> None:
    """Charge les données dans Oracle via staging puis procédure PL/SQL."""
    cursor = connection.cursor()

    # Vider le staging
    logger.info("Nettoyage de la table staging...")
    cursor.execute("DELETE FROM expenses_staging")

    # Insérer dans le staging
    rows = list(petl.toarray(data))
    cursor.executemany(
        "INSERT INTO expenses_staging (dates, usd, rate, cad) VALUES (:1, :2, :3, :4)",
        rows
    )
    logger.info(f"{cursor.rowcount} lignes insérées dans le staging.")

    # Appeler la procédure de transformation PL/SQL
    logger.info("Appel de la procédure PL/SQL transform_expenses...")
    cursor.callproc("transform_expenses")

    connection.commit()
    logger.info("Chargement terminé avec succès.")
    cursor.close()


def main():
    try:
        # EXTRACT
        exch_rates = extract_exchange_rates(API_URL, START_DATE)
        expenses   = extract_expenses(XLSX_FILE, SHEET_NAME)

        # TRANSFORM
        data = transform(exch_rates, expenses)

        # LOAD
        logger.info("Connexion à Oracle...")
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        load(connection, data)
        connection.close()
        logger.info("Pipeline ETL exécuté avec succès ✅")

    except requests.exceptions.RequestException as e:
        logger.error(f"Erreur API : {e}")
        sys.exit(1)
    except oracledb.DatabaseError as e:
        logger.error(f"Erreur Oracle : {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erreur inattendue : {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
