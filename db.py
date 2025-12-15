import psycopg2
import pandas as pd
import streamlit as st
from contextlib import contextmanager

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'database': 'smart_city',  # Changez selon votre nom de BDD
    'user': 'postgres',            # Changez selon votre utilisateur
    'password': 'anaghim123'   # Changez selon votre mot de passe
}

@contextmanager
def get_db_connection():
    """Context manager pour la connexion à PostgreSQL"""
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        yield conn
    except psycopg2.Error as e:
        st.error(f"❌ Erreur de connexion à la base de données: {e}")
        yield None
    finally:
        if conn:
            conn.close()

@st.cache_data(ttl=300)  # Cache pendant 5 minutes
def execute_query(query, params=None):
    """Exécute une requête SQL et retourne un DataFrame"""
    with get_db_connection() as conn:
        if conn:
            try:
                df = pd.read_sql_query(query, conn, params=params)
                return df
            except Exception as e:
                st.error(f"❌ Erreur lors de l'exécution de la requête: {e}")
                return pd.DataFrame()
    return pd.DataFrame()

# Requêtes SQL adaptées à VOS vues existantes
QUERIES = {
    # VUE 1: Zones polluées (retourne localisation et pollution_moyenne)
    'zones_polluees': """
        SELECT 
            localisation,
            pollution_moyenne,
            CASE 
                WHEN pollution_moyenne > 55 THEN 'critical'
                WHEN pollution_moyenne > 35 THEN 'warning'
                ELSE 'good'
            END AS status
        FROM zones_polluees_24h 
        ORDER BY pollution_moyenne DESC;
    """,
    
    # VUE 2: Disponibilité capteurs (retourne localisation et taux_disponibilite)
    'disponibilite_capteurs': """
        SELECT 
            localisation AS district,
            ROUND(taux_disponibilite::numeric, 1) AS taux_disponibilite
        FROM disponibilite_capteurs 
        ORDER BY taux_disponibilite DESC;
    """,
    
    # VUE 3: Citoyens engagés (retourne id_citoyen, nom, score_eco)
    'citoyens_engages': """
        SELECT 
            id_citoyen,
            nom,
            score_eco AS score_engagement
        FROM citoyens_plus_engages 
        LIMIT 10;
    """,
    
    # VUE 4: Interventions prédictives (retourne nb_interventions, economie_co2)
    'interventions_predictives': """
        SELECT 
            nb_interventions AS nombre_interventions,
            economie_co2
        FROM interventions_predictives_mois;
    """,
    
    # VUE 5: Trajets éco (retourne id_trajet, origine, dest, eco_co2, immatriculation)
    'trajets_eco': """
        SELECT 
            id_trajet,
            origine,
            dest,
            eco_co2 AS economie_co2,
            immatriculation,
            CONCAT(origine, ' → ', dest) AS trajet
        FROM trajets_eco_co2 
        ORDER BY eco_co2 DESC 
        LIMIT 10;
    """,
    
    # Statistiques générales (requêtes directes sur les tables)
    'stats_generales': """
        SELECT 
            (SELECT COUNT(*) FROM capteur WHERE statut_actif = TRUE) as capteurs_actifs,
            (SELECT COUNT(*) FROM capteur) as capteurs_total,
            (SELECT COUNT(*) FROM citoyen) as citoyens_total,
            (SELECT COALESCE(SUM(eco_co2), 0) FROM trajet) as co2_economise_total
    """,
    
    # Détails des capteurs par type de mesure pour les graphiques
    'mesures_detaillees': """
        SELECT 
            c.localisation AS zone,
            m.type_mesure,
            AVG(m.valeur) AS valeur_moyenne
        FROM mesure_capteur m
        JOIN capteur c ON m.uuid_capteur = c.uuid
        WHERE m.horodatage >= NOW() - INTERVAL '24 hours'
        GROUP BY c.localisation, m.type_mesure
        ORDER BY c.localisation, m.type_mesure;
    """,
    
    # Stats capteurs par district
    'capteurs_par_district': """
        SELECT 
            localisation AS district,
            COUNT(*) AS total,
            COUNT(*) FILTER (WHERE statut_actif = TRUE) AS actif,
            COUNT(*) FILTER (WHERE statut_maintenance = TRUE) AS maintenance,
            COUNT(*) FILTER (WHERE statut_hors_service = TRUE) AS hors_service
        FROM capteur
        GROUP BY localisation
        ORDER BY localisation;
    """,
    
    # Interventions par mois (historique 6 mois)
    'interventions_historique': """
        SELECT 
            TO_CHAR(date_heure, 'Mon') AS mois,
            COUNT(*) FILTER (WHERE nature_predective = TRUE) AS predictives,
            COUNT(*) FILTER (WHERE nature_corrective = TRUE) AS correctives,
            COUNT(*) FILTER (WHERE nature_curative = TRUE) AS curatives,
            SUM(cout) FILTER (WHERE nature_predective = TRUE) AS economie
        FROM intervention
        WHERE date_heure >= NOW() - INTERVAL '6 months'
        GROUP BY TO_CHAR(date_heure, 'Mon'), EXTRACT(MONTH FROM date_heure)
        ORDER BY EXTRACT(MONTH FROM date_heure) DESC
        LIMIT 5;
    """
}

def get_zones_polluees():
    """Récupère les zones polluées des dernières 24h"""
    return execute_query(QUERIES['zones_polluees'])

def get_disponibilite_capteurs():
    """Récupère la disponibilité des capteurs par district"""
    return execute_query(QUERIES['disponibilite_capteurs'])

def get_citoyens_engages():
    """Récupère les citoyens les plus engagés"""
    return execute_query(QUERIES['citoyens_engages'])

def get_interventions_predictives():
    """Récupère les interventions prédictives du mois"""
    return execute_query(QUERIES['interventions_predictives'])

def get_trajets_eco():
    """Récupère les trajets avec la plus grande économie de CO2"""
    return execute_query(QUERIES['trajets_eco'])

def get_stats_generales():
    """Récupère les statistiques générales"""
    return execute_query(QUERIES['stats_generales'])

def get_mesures_detaillees():
    """Récupère les mesures détaillées par type"""
    return execute_query(QUERIES['mesures_detaillees'])

def get_capteurs_par_district():
    """Récupère le détail des capteurs par district"""
    return execute_query(QUERIES['capteurs_par_district'])

def get_interventions_historique():
    """Récupère l'historique des interventions"""
    return execute_query(QUERIES['interventions_historique'])

def test_connection():
    """Test la connexion à la base de données"""
    with get_db_connection() as conn:
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT version();")
                version = cursor.fetchone()
                print("✅ Connexion réussie à PostgreSQL!")
                print(f"   Version: {version[0]}")
                cursor.close()
                return True
            except Exception as e:
                print(f"❌ Erreur: {e}")
                return False
        else:
            print("❌ Échec de la connexion à PostgreSQL")
            return False