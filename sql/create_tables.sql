-- Table de staging (données brutes)
CREATE TABLE expenses_staging (
    dates   DATE,
    usd     NUMBER(10,5),
    rate    NUMBER(10,5),
    cad     NUMBER(10,5)
);

-- Table nettoyée avec catégorie
CREATE TABLE expenses_cleaned (
    id          NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    date_op     DATE,
    montant_usd NUMBER(10,5),
    montant_cad NUMBER(10,5),
    rate        NUMBER(10,5),
    categorie   VARCHAR2(20),
    loaded_at   DATE DEFAULT SYSDATE
);
