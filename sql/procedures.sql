-- Procédure de transformation staging -> cleaned
CREATE OR REPLACE PROCEDURE transform_expenses AS
BEGIN
    -- Vider la table cible avant rechargement
    DELETE FROM expenses_cleaned;

    -- Insérer avec transformation et catégorisation
    INSERT INTO expenses_cleaned (date_op, montant_usd, montant_cad, rate, categorie)
    SELECT
        dates,
        usd,
        cad,
        rate,
        CASE
            WHEN usd > 1000 THEN 'High'
            WHEN usd > 500  THEN 'Medium'
            ELSE                 'Low'
        END AS categorie
    FROM expenses_staging
    WHERE dates IS NOT NULL
      AND usd   IS NOT NULL;

    COMMIT;
    DBMS_OUTPUT.PUT_LINE('Transformation terminée : ' || SQL%ROWCOUNT || ' lignes insérées.');

EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('Erreur lors de la transformation : ' || SQLERRM);
        RAISE;
END transform_expenses;
/

-- Procédure de nettoyage du staging
CREATE OR REPLACE PROCEDURE clean_staging AS
BEGIN
    DELETE FROM expenses_staging;
    COMMIT;
    DBMS_OUTPUT.PUT_LINE('Staging vidé avec succès.');
END clean_staging;
/
