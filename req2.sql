
SET session_replication_role = 'replica';



-- Suppression dans l'ordre inverse des dépendances
TRUNCATE TABLE Trajet CASCADE;
TRUNCATE TABLE Vehicule CASCADE;
TRUNCATE TABLE Participe_a CASCADE;
TRUNCATE TABLE Consultation_citoyenne CASCADE;
TRUNCATE TABLE Citoyen CASCADE;
TRUNCATE TABLE Assigne CASCADE;
TRUNCATE TABLE Intervention CASCADE;
TRUNCATE TABLE Technicien CASCADE;
TRUNCATE TABLE Mesure_capteur CASCADE;
TRUNCATE TABLE Capteur CASCADE;
TRUNCATE TABLE Proprietaire CASCADE;

-- Réactiver les contraintes
SET session_replication_role = 'origin';

-- Réinitialiser les séquences des ID auto-incrémentés
ALTER SEQUENCE IF EXISTS proprietaire_id_proprietaire_seq RESTART WITH 1;
ALTER SEQUENCE IF EXISTS technicien_id_technicien_seq RESTART WITH 1;
ALTER SEQUENCE IF EXISTS mesure_capteur_id_mesure_seq RESTART WITH 1;
ALTER SEQUENCE IF EXISTS intervention_id_intervention_seq RESTART WITH 1;
ALTER SEQUENCE IF EXISTS citoyen_id_citoyen_seq RESTART WITH 1;
ALTER SEQUENCE IF EXISTS consultation_citoyenne_id_consultation_seq RESTART WITH 1;
ALTER SEQUENCE IF EXISTS trajet_id_trajet_seq RESTART WITH 1;


-- INSERTION DES NOUVELLES DONNÉES


-- TABLE: Proprietaire 
INSERT INTO Proprietaire (coordonnees_nom, coordonnees_adresse, coordonnees_telephone, coordonnees_email)
VALUES
('Municipalité de Sousse', 'Avenue Habib Bourguiba, Sousse', '73220000', 'contact@sousse.tn'),
('SmartCity Partner', 'Zone industrielle Kalaa Kebira', '73123456', 'info@smartcity.com'),
('Tunisian Green Energy', 'Technopole Sousse', '73345678', 'contact@tge.tn'),
('EcoTech Solutions', 'Sahloul 4, Sousse', '73456789', 'support@ecotech.tn'),
('Urban Sensors SARL', 'Rue Farhat Hached, Sousse', '73234567', 'urban@sensors.tn'),
('Ministère de l''Environnement', 'Cité administrative Sousse', '73298765', 'env@ministere.gov.tn'),
('STEG Énergies Renouvelables', 'Boulevard 14 Janvier, Sousse', '73334455', 'steg.er@steg.tn'),
('Orange Tunisie Smart City', 'Avenue Mohamed Ali, Sousse', '73445566', 'smartcity@orange.tn'),
('Tunisie Telecom IoT', 'Route Touristique, Sousse', '73556677', 'iot@tunisietelecom.tn'),
('Consortium Neo-Sousse 2030', 'Port de plaisance, Sousse', '73667788', 'consortium@neosousse.tn');


-- TABLE: Capteur 
INSERT INTO Capteur
(UUID, type_air, type_trafic, type_energie, type_dechets, type_eclairage,
 localisation, statut_actif, statut_maintenance, statut_hors_service,
 date_installation, id_proprietaire)
VALUES
-- Capteurs d'air
('11111111-1111-1111-1111-111111111111', TRUE, FALSE, FALSE, FALSE, FALSE,
 'Centre-ville', TRUE, FALSE, FALSE, '2024-01-15', 1),
('33333333-3333-3333-3333-333333333333', TRUE, FALSE, FALSE, FALSE, FALSE,
 'Sahloul', TRUE, FALSE, FALSE, '2024-02-20', 1),
('66666666-6666-6666-6666-666666666666', TRUE, FALSE, FALSE, FALSE, FALSE,
 'Port de Sousse', TRUE, FALSE, FALSE, '2024-05-10', 6),
('77777777-7777-7777-7777-777777777777', TRUE, FALSE, FALSE, FALSE, FALSE,
 'Zone industrielle Kalaa', FALSE, TRUE, FALSE, '2024-06-15', 2),

-- Capteurs de trafic
('22222222-2222-2222-2222-222222222222', FALSE, TRUE, FALSE, FALSE, FALSE,
 'Zone touristique', TRUE, FALSE, FALSE, '2024-03-10', 2),
('44444444-4444-4444-4444-444444444444', FALSE, TRUE, FALSE, FALSE, FALSE,
 'Gare ferroviaire', TRUE, FALSE, FALSE, '2024-04-01', 3),
('88888888-8888-8888-8888-888888888888', FALSE, TRUE, FALSE, FALSE, FALSE,
 'Avenue Habib Bourguiba', TRUE, FALSE, FALSE, '2024-07-05', 8),
('99999999-9999-9999-9999-999999999999', FALSE, TRUE, FALSE, FALSE, FALSE,
 'Rond-point Yasser Arafat', TRUE, FALSE, FALSE, '2024-08-20', 1),

-- Capteurs d'énergie
('55555555-5555-5555-5555-555555555555', FALSE, FALSE, TRUE, FALSE, FALSE,
 'Zone industrielle', TRUE, FALSE, FALSE, '2024-01-25', 4),
('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', FALSE, FALSE, TRUE, FALSE, FALSE,
 'Université de Sousse', TRUE, FALSE, FALSE, '2024-09-01', 7),

-- Capteurs de déchets
('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', FALSE, FALSE, FALSE, TRUE, FALSE,
 'Marché central', TRUE, FALSE, FALSE, '2024-03-15', 5),
('cccccccc-cccc-cccc-cccc-cccccccccccc', FALSE, FALSE, FALSE, TRUE, FALSE,
 'Cité Erriadh', TRUE, FALSE, FALSE, '2024-04-20', 1),

-- Capteurs d'éclairage
('dddddddd-dddd-dddd-dddd-dddddddddddd', FALSE, FALSE, FALSE, FALSE, TRUE,
 'Boulevard 14 Janvier', TRUE, FALSE, FALSE, '2024-02-10', 9),
('eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', FALSE, FALSE, FALSE, FALSE, TRUE,
 'Parc El Kantaoui', FALSE, FALSE, TRUE, '2024-05-25', 10),
('ffffffff-ffff-ffff-ffff-ffffffffffff', FALSE, FALSE, FALSE, FALSE, TRUE,
 'Corniche Sousse', TRUE, FALSE, FALSE, '2024-06-30', 10);


-- TABLE: Mesure_capteur (25 mesures réalistes)
INSERT INTO Mesure_capteur (horodatage, valeur, unite, type_mesure, uuid_capteur)
VALUES
-- Mesures qualité de l'air (PM2.5)
(NOW() - INTERVAL '1 hour', 95, 'µg/m³', 'air', '11111111-1111-1111-1111-111111111111'),
(NOW() - INTERVAL '3 hours', 88, 'µg/m³', 'air', '11111111-1111-1111-1111-111111111111'),
(NOW() - INTERVAL '6 hours', 102, 'µg/m³', 'air', '11111111-1111-1111-1111-111111111111'),
(NOW() - INTERVAL '12 hours', 78, 'µg/m³', 'air', '11111111-1111-1111-1111-111111111111'),
(NOW() - INTERVAL '2 hours', 65, 'µg/m³', 'air', '33333333-3333-3333-3333-333333333333'),
(NOW() - INTERVAL '5 hours', 72, 'µg/m³', 'air', '33333333-3333-3333-3333-333333333333'),
(NOW() - INTERVAL '1 hour', 110, 'µg/m³', 'air', '66666666-6666-6666-6666-666666666666'),
(NOW() - INTERVAL '4 hours', 125, 'µg/m³', 'air', '77777777-7777-7777-7777-777777777777'),

-- Mesures trafic (véhicules/heure)
(NOW() - INTERVAL '30 minutes', 140, 'veh/h', 'trafic', '22222222-2222-2222-2222-222222222222'),
(NOW() - INTERVAL '2 hours', 120, 'veh/h', 'trafic', '22222222-2222-2222-2222-222222222222'),
(NOW() - INTERVAL '1 hour', 210, 'veh/h', 'trafic', '44444444-4444-4444-4444-444444444444'),
(NOW() - INTERVAL '3 hours', 185, 'veh/h', 'trafic', '44444444-4444-4444-4444-444444444444'),
(NOW() - INTERVAL '45 minutes', 320, 'veh/h', 'trafic', '88888888-8888-8888-8888-888888888888'),
(NOW() - INTERVAL '2 hours', 275, 'veh/h', 'trafic', '88888888-8888-8888-8888-888888888888'),
(NOW() - INTERVAL '1 hour', 195, 'veh/h', 'trafic', '99999999-9999-9999-9999-999999999999'),

-- Mesures énergie (kWh)
(NOW() - INTERVAL '1 hour', 1250, 'kWh', 'energie', '55555555-5555-5555-5555-555555555555'),
(NOW() - INTERVAL '3 hours', 1180, 'kWh', 'energie', '55555555-5555-5555-5555-555555555555'),
(NOW() - INTERVAL '2 hours', 890, 'kWh', 'energie', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'),

-- Mesures déchets (kg)
(NOW() - INTERVAL '4 hours', 450, 'kg', 'dechets', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'),
(NOW() - INTERVAL '8 hours', 520, 'kg', 'dechets', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'),
(NOW() - INTERVAL '6 hours', 280, 'kg', 'dechets', 'cccccccc-cccc-cccc-cccc-cccccccccccc'),

-- Mesures éclairage (lux)
(NOW() - INTERVAL '30 minutes', 75, 'lux', 'eclairage', 'dddddddd-dddd-dddd-dddd-dddddddddddd'),
(NOW() - INTERVAL '2 hours', 68, 'lux', 'eclairage', 'dddddddd-dddd-dddd-dddd-dddddddddddd'),
(NOW() - INTERVAL '1 hour', 82, 'lux', 'eclairage', 'ffffffff-ffff-ffff-ffff-ffffffffffff'),
(NOW() - INTERVAL '5 hours', 70, 'lux', 'eclairage', 'ffffffff-ffff-ffff-ffff-ffffffffffff');


-- TABLE: Technicien 
INSERT INTO Technicien (nom, certification)
VALUES
('Ali Ben Salah', 'Maintenance IoT Niveau 3'),
('Sami Trabelsi', 'Validation IA & Machine Learning'),
('Noura Ghannouchi', 'Capteurs urbains & Environnement'),
('Yassine Kallel', 'Maintenance prédictive avancée'),
('Salma Ben Amor', 'Analyse environnementale'),
('Mehdi Gharbi', 'Réseaux IoT & Connectivité'),
('Rim Bouaziz', 'Systèmes énergétiques intelligents'),
('Karim Jemli', 'Maintenance corrective & Urgences'),
('Leila Mansour', 'Validation qualité & Conformité'),
('Tarek Oueslati', 'Capteurs atmosphériques');


-- TABLE: Intervention (12 interventions)
INSERT INTO Intervention
(date_heure, nature_curative, nature_corrective, nature_predective,
 duree, cout, impact_env, uuid_capteur)
VALUES
(NOW() - INTERVAL '12 days', FALSE, FALSE, TRUE, '2 hours', 320, 30,
 '11111111-1111-1111-1111-111111111111'),
(NOW() - INTERVAL '6 days', FALSE, TRUE, FALSE, '1.5 hours', 180, 12,
 '22222222-2222-2222-2222-222222222222'),
(NOW() - INTERVAL '3 days', FALSE, FALSE, TRUE, '2.5 hours', 400, 45,
 '33333333-3333-3333-3333-333333333333'),
(NOW() - INTERVAL '1 day', TRUE, FALSE, FALSE, '3 hours', 500, 8,
 '44444444-4444-4444-4444-444444444444'),
(NOW() - INTERVAL '15 days', FALSE, FALSE, TRUE, '1.5 hours', 280, 35,
 '55555555-5555-5555-5555-555555555555'),
(NOW() - INTERVAL '8 days', FALSE, TRUE, FALSE, '2 hours', 350, 18,
 '66666666-6666-6666-6666-666666666666'),
(NOW() - INTERVAL '20 days', TRUE, FALSE, FALSE, '4 hours', 650, 5,
 '77777777-7777-7777-7777-777777777777'),
(NOW() - INTERVAL '5 days', FALSE, FALSE, TRUE, '2 hours', 380, 42,
 '88888888-8888-8888-8888-888888888888'),
(NOW() - INTERVAL '10 days', FALSE, TRUE, FALSE, '1 hour', 200, 15,
 '99999999-9999-9999-9999-999999999999'),
(NOW() - INTERVAL '2 days', FALSE, FALSE, TRUE, '2.5 hours', 420, 38,
 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'),
(NOW() - INTERVAL '7 days', FALSE, TRUE, FALSE, '1.5 hours', 250, 20,
 'dddddddd-dddd-dddd-dddd-dddddddddddd'),
(NOW() - INTERVAL '4 days', FALSE, FALSE, TRUE, '3 hours', 480, 50,
 'ffffffff-ffff-ffff-ffff-ffffffffffff');


-- TABLE: Assigne (12 assignations - chaque intervention a 2 techniciens)
INSERT INTO Assigne (id_intervention, id_technicien_intervient, id_technicien_valide)
VALUES
(1, 1, 2),
(2, 3, 2),
(3, 4, 5),
(4, 1, 5),
(5, 6, 7),
(6, 8, 9),
(7, 10, 2),
(8, 3, 4),
(9, 6, 5),
(10, 1, 9),
(11, 7, 2),
(12, 4, 9);


-- TABLE: Citoyen 
INSERT INTO Citoyen
(nom, adresse, coordonnees, score_eco, pref_mobilite, historique_parti)
VALUES
('Mohamed Ali Hamdi', 'Sousse Riadh', 'mohamed.hamdi@email.com', 85, 'Transport public', 'Consultation climat 2024, Plan mobilité'),
('Ines Mabrouk', 'Hammam Sousse', 'ines.mabrouk@email.com', 92, 'Vélo', 'Mobilité durable, Ville verte 2025'),
('Karim Zidi', 'Sahloul 3', 'karim.zidi@email.com', 78, 'Covoiturage', 'Réduction CO₂, Énergie renouvelable'),
('Amira Fakhfakh', 'Centre-ville Sousse', 'amira.fakhfakh@email.com', 88, 'Marche à pied', 'Ville verte, Espaces piétons'),
('Nabil Triki', 'Cité Erriadh', 'nabil.triki@email.com', 94, 'Vélo électrique', 'Climat 2024, Mobilité 2025, Énergie'),
('Sonia Cherif', 'Zone touristique', 'sonia.cherif@email.com', 81, 'Transport public', 'Réduction pollution, Ville durable'),
('Hichem Bouazizi', 'Port de Sousse', 'hichem.b@email.com', 76, 'Covoiturage', 'Consultation climat'),
('Rania Slimani', 'Avenue Mohamed V', 'rania.slimani@email.com', 89, 'Vélo', 'Mobilité durable, Ville verte'),
('Fares Mejri', 'Khezama Est', 'fares.mejri@email.com', 95, 'Transport public', 'Toutes consultations 2024-2025'),
('Lamia Baccouche', 'Sousse Jawhara', 'lamia.baccouche@email.com', 83, 'Marche à pied', 'Espaces verts, Réduction CO₂'),
('Wassim Dridi', 'Kalaa Kebira', 'wassim.dridi@email.com', 87, 'Vélo électrique', 'Mobilité durable, Énergie propre'),
('Nejla Haddad', 'Sahloul 4', 'nejla.haddad@email.com', 90, 'Transport public', 'Plan climat, Ville intelligente');


-- TABLE: Consultation_citoyenne 
INSERT INTO Consultation_citoyenne (description)
VALUES
('Plan de mobilité durable Neo-Sousse 2030'),
('Réduction de la pollution urbaine'),
('Transition énergétique locale'),
('Aménagement d''espaces verts urbains'),
('Gestion intelligente des déchets'),
('Optimisation de l''éclairage public'),
('Développement du réseau cyclable'),
('Qualité de l''air et santé publique'),
('Véhicules autonomes et mobilité partagée'),
('Smart Grid et énergies renouvelables');


-- TABLE: Participe_a 
INSERT INTO Participe_a (id_citoyen, id_consultation)
VALUES
(1, 1), (1, 2), (1, 8),
(2, 1), (2, 2), (2, 4), (2, 7),
(3, 3), (3, 9),
(4, 2), (4, 4),
(5, 1), (5, 3), (5, 8), (5, 10),
(6, 2), (6, 8),
(7, 2),
(8, 1), (8, 4), (8, 7),
(9, 1), (9, 2), (9, 3), (9, 4), (9, 5), (9, 6), (9, 7), (9, 8), (9, 9), (9, 10),
(10, 4), (10, 3),
(11, 1), (11, 3), (11, 10),
(12, 1), (12, 8), (12, 9);


-- TABLE: Vehicule (10 véh
INSERT INTO Vehicule (immatriculation, type, energie)
VALUES
('203TN1234', 'Navette autonome 12 places', 'Électrique 100%'),
('203TN5678', 'Camion intelligent collecte', 'Hybride diesel-électrique'),
('203TN9012', 'Bus autonome 40 places', 'Électrique 100%'),
('203TN3456', 'Navette autonome 8 places', 'Électrique 100%'),
('203TN7890', 'Véhicule maintenance urbain', 'Hybride essence-électrique'),
('203TN2468', 'Bus autonome 60 places', 'Hydrogène'),
('203TN1357', 'Navette touristique', 'Électrique solaire'),
('203TN8024', 'Camion nettoyage intelligent', 'Électrique 100%'),
('203TN5791', 'Minibus autonome 25 places', 'Électrique 100%'),
('203TN6802', 'Véhicule urgence autonome', 'Hybride rechargeable');


-- TABLE: Trajet (15 trajets avec économies CO₂)
INSERT INTO Trajet
(origine, dest, duree, eco_co2, immatriculation)
VALUES
('Centre-ville', 'Zone industrielle', '35 minutes', 14, '203TN1234'),
('Gare ferroviaire', 'Université de Sousse', '20 minutes', 8, '203TN1234'),
('Port de Sousse', 'Centre-ville', '50 minutes', 22, '203TN5678'),
('Sahloul', 'Centre-ville', '25 minutes', 10, '203TN9012'),
('Zone touristique', 'Gare ferroviaire', '40 minutes', 18, '203TN9012'),
('Hammam Sousse', 'Sousse Riadh', '15 minutes', 6, '203TN3456'),
('Technopole', 'Port de Sousse', '45 minutes', 20, '203TN7890'),
('Avenue Bourguiba', 'Zone industrielle', '30 minutes', 12, '203TN2468'),
('Corniche', 'Port El Kantaoui', '55 minutes', 25, '203TN1357'),
('Marché central', 'Cité Erriadh', '18 minutes', 7, '203TN8024'),
('Gare', 'Zone touristique', '28 minutes', 11, '203TN5791'),
('Université', 'Technopole Sousse', '12 minutes', 5, '203TN6802'),
('Sahloul 4', 'Hammam Sousse', '22 minutes', 9, '203TN3456'),
('Centre-ville', 'Port El Kantaoui', '60 minutes', 28, '203TN9012'),
('Zone industrielle', 'Kalaa Kebira', '38 minutes', 16, '203TN5678');


