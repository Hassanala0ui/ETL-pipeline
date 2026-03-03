-- Vue agrégée par mois pour les équipes d'exploitation
CREATE OR REPLACE VIEW v_monthly_expenses AS
SELECT
    TO_CHAR(date_op, 'YYYY-MM')    AS mois,
    categorie,
    COUNT(*)                        AS nb_transactions,
    ROUND(SUM(montant_usd), 2)      AS total_usd,
    ROUND(SUM(montant_cad), 2)      AS total_cad,
    ROUND(AVG(rate), 5)             AS taux_moyen
FROM expenses_cleaned
GROUP BY TO_CHAR(date_op, 'YYYY-MM'), categorie
ORDER BY mois, categorie;

-- Vue des dépenses élevées uniquement
CREATE OR REPLACE VIEW v_high_expenses AS
SELECT
    date_op,
    montant_usd,
    montant_cad,
    rate,
    loaded_at
FROM expenses_cleaned
WHERE categorie = 'High'
ORDER BY date_op DESC;
