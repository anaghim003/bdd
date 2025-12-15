-- Supprimer la vue si elle existe déjà
DROP VIEW IF EXISTS zones_polluees_24h;
DROP VIEW IF EXISTS disponibilite_capteurs;
DROP VIEW IF EXISTS citoyens_plus_engages;
DROP VIEW IF EXISTS interventions_predictives_mois;
DROP VIEW IF EXISTS trajets_eco_co2;
-- Créer la vue
CREATE VIEW zones_polluees_24h AS
SELECT
    c.localisation,
    AVG(m.valeur) AS pollution_moyenne
FROM Capteur c
JOIN Mesure_capteur m
    ON c.UUID = m.uuid_capteur
WHERE m.type_mesure = 'air'
    AND m.horodatage >= NOW() - INTERVAL '24 hours'
GROUP BY c.localisation;



CREATE VIEW disponibilite_capteurs AS
SELECT 
    localisation,
    COUNT(*) FILTER (WHERE statut_actif = TRUE) * 100.0 / COUNT(*) 
        AS taux_disponibilite
FROM Capteur
GROUP BY localisation;



CREATE VIEW citoyens_plus_engages AS
SELECT 
    id_citoyen,
    nom,
    score_eco
FROM Citoyen
ORDER BY score_eco DESC;



CREATE VIEW interventions_predictives_mois AS
SELECT 
    COUNT(*) AS nb_interventions,
    SUM(impact_env) AS economie_co2
FROM Intervention
WHERE nature_predective = TRUE
  AND date_heure >= date_trunc('month', CURRENT_DATE);


CREATE VIEW trajets_eco_co2 AS
SELECT 
    t.id_trajet,
    t.origine,
    t.dest,
    t.eco_co2,
    v.immatriculation
FROM Trajet t
JOIN Vehicule v 
    ON t.immatriculation = v.immatriculation;
