CREATE TABLE Proprietaire (
    id_proprietaire SERIAL PRIMARY KEY,
    coordonnees_nom VARCHAR(100),
    coordonnees_adresse TEXT,
    coordonnees_telephone VARCHAR(20),
    coordonnees_email VARCHAR(100)
);
CREATE TABLE Capteur (
    UUID UUID PRIMARY KEY,
    type_air BOOLEAN,
    type_trafic BOOLEAN,
    type_energie BOOLEAN,
    type_dechets BOOLEAN,
    type_eclairage BOOLEAN,
    localisation VARCHAR(100),
    statut_actif BOOLEAN,
    statut_maintenance BOOLEAN,
    statut_hors_service BOOLEAN,
    date_installation DATE,
    id_proprietaire INT,
    CONSTRAINT fk_capteur_proprietaire
        FOREIGN KEY (id_proprietaire)
        REFERENCES Proprietaire(id_proprietaire)
);
CREATE TABLE Mesure_capteur (
    id_mesure SERIAL PRIMARY KEY,
    horodatage TIMESTAMP,
    valeur NUMERIC,
    unite VARCHAR(20),
    type_mesure VARCHAR(50),
    uuid_capteur UUID,
    CONSTRAINT fk_mesure_capteur
        FOREIGN KEY (uuid_capteur)
        REFERENCES Capteur(UUID)
);
CREATE TABLE Intervention (
    id_intervention SERIAL PRIMARY KEY,
    date_heure TIMESTAMP,
    nature_curative BOOLEAN,
    nature_corrective BOOLEAN,
    nature_predective BOOLEAN,
    duree INTERVAL,
    cout NUMERIC,
    impact_env NUMERIC,
    uuid_capteur UUID,
    CONSTRAINT fk_intervention_capteur
        FOREIGN KEY (uuid_capteur)
        REFERENCES Capteur(UUID)
);
CREATE TABLE Technicien (
    id_technicien SERIAL PRIMARY KEY,
    nom VARCHAR(100),
    certification VARCHAR(100)
);
CREATE TABLE Assigne (
    id_intervention INT,
    id_technicien_intervient INT,
    id_technicien_valide INT,
    PRIMARY KEY (id_intervention, id_technicien_intervient, id_technicien_valide),
    CONSTRAINT fk_assigne_intervention
        FOREIGN KEY (id_intervention)
        REFERENCES Intervention(id_intervention),
    CONSTRAINT fk_assigne_technicien_intervient
        FOREIGN KEY (id_technicien_intervient)
        REFERENCES Technicien(id_technicien),
    CONSTRAINT fk_assigne_technicien_valide
        FOREIGN KEY (id_technicien_valide)
        REFERENCES Technicien(id_technicien)
);
CREATE TABLE Citoyen (
    id_citoyen SERIAL PRIMARY KEY,
    nom VARCHAR(100),
    adresse TEXT,
    coordonnees VARCHAR(100),
    score_eco INT,
    pref_mobilite VARCHAR(50),
    historique_parti TEXT
);
CREATE TABLE Consultation_citoyenne (
    id_consultation SERIAL PRIMARY KEY,
    description TEXT
);
CREATE TABLE Participe_a (
    id_citoyen INT,
    id_consultation INT,
    PRIMARY KEY (id_citoyen, id_consultation),
    CONSTRAINT fk_participe_citoyen
        FOREIGN KEY (id_citoyen)
        REFERENCES Citoyen(id_citoyen),
    CONSTRAINT fk_participe_consultation
        FOREIGN KEY (id_consultation)
        REFERENCES Consultation_citoyenne(id_consultation)
);
CREATE TABLE Vehicule (
    immatriculation VARCHAR(20) PRIMARY KEY,
    type VARCHAR(50),
    energie VARCHAR(50)
);
CREATE TABLE Trajet (
    id_trajet SERIAL PRIMARY KEY,
    origine VARCHAR(100),
    dest VARCHAR(100),
    duree INTERVAL,
    eco_co2 NUMERIC,
    immatriculation VARCHAR(20),
    CONSTRAINT fk_trajet_vehicule
        FOREIGN KEY (immatriculation)
        REFERENCES Vehicule(immatriculation)
);
CREATE INDEX idx_capteur_localisation ON Capteur(localisation);
CREATE INDEX idx_mesure_horodatage ON Mesure_capteur(horodatage);
CREATE INDEX idx_intervention_date ON Intervention(date_heure);
CREATE INDEX idx_trajet_co2 ON Trajet(eco_co2);
