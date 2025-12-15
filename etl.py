"""
Script ETL (Extract, Transform, Load) pour la plateforme Smart City Analytics
Automatise l'extraction, la transformation et le chargement des données urbaines
"""

import psycopg2
import pandas as pd
from datetime import datetime, timedelta
import random
import json
from db import get_db_connection
import os

class SmartCityETL:
    """Classe principale pour les opérations ETL"""
    
    def __init__(self):
        self.timestamp = datetime.now()
        self.logs = []
        # Créer le dossier exports s'il n'existe pas
        os.makedirs('exports', exist_ok=True)
    
    def log(self, message, level="INFO"):
        """Enregistre un message de log"""
        log_entry = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'level': level,
            'message': message
        }
        self.logs.append(log_entry)
        print(f"[{log_entry['level']}] {log_entry['timestamp']} - {message}")
    
    # ========== EXTRACTION ==========
    
    def extraire_donnees_capteurs(self):
        """Extrait les données des capteurs"""
        self.log("Extraction des données capteurs...")
        
        query = """
        SELECT 
            c.uuid,
            c.type_air, c.type_trafic, c.type_energie, c.type_dechets, c.type_eclairage,
            c.localisation,
            c.statut_actif, c.statut_maintenance, c.statut_hors_service,
            c.date_installation,
            p.coordonnees_nom as proprietaire
        FROM capteur c
        LEFT JOIN proprietaire p ON c.id_proprietaire = p.id_proprietaire
        """
        
        with get_db_connection() as conn:
            if conn:
                try:
                    df = pd.read_sql_query(query, conn)
                    self.log(f"✅ {len(df)} capteurs extraits")
                    return df
                except Exception as e:
                    self.log(f"❌ Erreur extraction capteurs: {e}", "ERROR")
                    return pd.DataFrame()
        return pd.DataFrame()
    
    def extraire_mesures_recentes(self, heures=24):
        """Extrait les mesures des dernières heures"""
        self.log(f"Extraction des mesures des {heures} dernières heures...")
        
        query = """
        SELECT 
            m.id_mesure,
            m.horodatage,
            m.valeur,
            m.unite,
            m.type_mesure,
            c.uuid as capteur_uuid,
            c.localisation
        FROM mesure_capteur m
        JOIN capteur c ON m.uuid_capteur = c.uuid
        WHERE m.horodatage >= NOW() - INTERVAL '%s hours'
        ORDER BY m.horodatage DESC
        """
        
        with get_db_connection() as conn:
            if conn:
                try:
                    df = pd.read_sql_query(query, conn, params=(heures,))
                    self.log(f"✅ {len(df)} mesures extraites")
                    return df
                except Exception as e:
                    self.log(f"❌ Erreur extraction mesures: {e}", "ERROR")
                    return pd.DataFrame()
        return pd.DataFrame()
    
    def extraire_interventions(self):
        """Extrait les données d'interventions"""
        self.log("Extraction des interventions...")
        
        query = """
        SELECT 
            i.id_intervention,
            i.date_heure,
            i.nature_curative, i.nature_corrective, i.nature_predective,
            i.duree,
            i.cout,
            i.impact_env,
            c.uuid as capteur_uuid,
            c.localisation
        FROM intervention i
        JOIN capteur c ON i.uuid_capteur = c.uuid
        ORDER BY i.date_heure DESC
        """
        
        with get_db_connection() as conn:
            if conn:
                try:
                    df = pd.read_sql_query(query, conn)
                    self.log(f"✅ {len(df)} interventions extraites")
                    return df
                except Exception as e:
                    self.log(f"❌ Erreur extraction interventions: {e}", "ERROR")
                    return pd.DataFrame()
        return pd.DataFrame()
    
    # ========== TRANSFORMATION ==========
    
    def transformer_donnees_pollution(self, df_mesures):
        """Transforme les mesures en données de pollution agrégées"""
        self.log("Transformation des données de pollution...")
        
        if df_mesures.empty:
            self.log("⚠️  Aucune mesure à transformer", "WARNING")
            return pd.DataFrame()
        
        # Filtrer les mesures de qualité d'air
        df_air = df_mesures[df_mesures['type_mesure'] == 'air']
        
        if df_air.empty:
            self.log("⚠️  Aucune mesure d'air trouvée", "WARNING")
            return pd.DataFrame()
        
        # Agréger par localisation
        df_agregat = df_air.groupby('localisation').agg({
            'valeur': ['mean', 'max', 'min', 'count']
        }).reset_index()
        
        df_agregat.columns = ['localisation', 'moyenne', 'maximum', 'minimum', 'nb_mesures']
        
        # Calculer un score de qualité (0-100, 100 = excellent)
        def calculer_score_qualite(moyenne):
            if moyenne <= 12: return 100
            elif moyenne <= 35: return 75
            elif moyenne <= 55: return 50
            else: return 25
        
        df_agregat['score_qualite'] = df_agregat['moyenne'].apply(calculer_score_qualite)
        
        self.log(f"✅ Données transformées: {len(df_agregat)} enregistrements")
        return df_agregat
    
    def transformer_donnees_capteurs(self, df_capteurs):
        """Transforme les données capteurs pour analyse"""
        self.log("Transformation des données capteurs...")
        
        if df_capteurs.empty:
            return pd.DataFrame()
        
        # Déterminer le type principal de chaque capteur
        def determiner_type(row):
            if row['type_air']: return 'Air'
            if row['type_trafic']: return 'Trafic'
            if row['type_energie']: return 'Énergie'
            if row['type_dechets']: return 'Déchets'
            if row['type_eclairage']: return 'Éclairage'
            return 'Autre'
        
        df_capteurs['type_principal'] = df_capteurs.apply(determiner_type, axis=1)
        
        # Calculer l'âge du capteur en jours
        df_capteurs['age_jours'] = (
            datetime.now() - pd.to_datetime(df_capteurs['date_installation'])
        ).dt.days
        
        # Déterminer le statut
        def determiner_statut(row):
            if row['statut_actif']: return 'Actif'
            if row['statut_maintenance']: return 'Maintenance'
            if row['statut_hors_service']: return 'Hors Service'
            return 'Inconnu'
        
        df_capteurs['statut'] = df_capteurs.apply(determiner_statut, axis=1)
        
        self.log(f"✅ {len(df_capteurs)} capteurs transformés")
        return df_capteurs
    
    def calculer_kpi(self, df_capteurs, df_mesures, df_interventions):
        """Calcule les KPI principaux"""
        self.log("Calcul des KPI...")
        
        kpi = {
            'timestamp': self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            'capteurs': {
                'total': len(df_capteurs),
                'actifs': len(df_capteurs[df_capteurs['statut_actif'] == True]),
                'maintenance': len(df_capteurs[df_capteurs['statut_maintenance'] == True]),
                'hors_service': len(df_capteurs[df_capteurs['statut_hors_service'] == True]),
                'taux_disponibilite': 0
            },
            'mesures': {
                'total': len(df_mesures),
                'dernieres_24h': len(df_mesures[
                    pd.to_datetime(df_mesures['horodatage']) >= (datetime.now() - timedelta(hours=24))
                ]) if not df_mesures.empty else 0
            },
            'interventions': {
                'total': len(df_interventions),
                'predictives': len(df_interventions[df_interventions['nature_predective'] == True]) if not df_interventions.empty else 0,
                'correctives': len(df_interventions[df_interventions['nature_corrective'] == True]) if not df_interventions.empty else 0,
                'curatives': len(df_interventions[df_interventions['nature_curative'] == True]) if not df_interventions.empty else 0
            }
        }
        
        # Calculer le taux de disponibilité
        if kpi['capteurs']['total'] > 0:
            kpi['capteurs']['taux_disponibilite'] = round(
                (kpi['capteurs']['actifs'] / kpi['capteurs']['total']) * 100, 2
            )
        
        self.log(f"✅ KPI calculés - Disponibilité: {kpi['capteurs']['taux_disponibilite']}%")
        return kpi
    
    # ========== CHARGEMENT ==========
    
    def exporter_kpi_json(self, kpi, filename='exports/kpi_latest.json'):
        """Exporte les KPI en JSON"""
        self.log(f"Export des KPI vers {filename}...")
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(kpi, f, indent=2, ensure_ascii=False)
            self.log(f"✅ KPI exportés vers {filename}")
            return True
        except Exception as e:
            self.log(f"❌ Erreur export KPI: {e}", "ERROR")
            return False
    
    # ========== PROCESSUS COMPLET ==========
    
    def executer_pipeline_complet(self):
        """Exécute le pipeline ETL complet"""
        self.log("=" * 60)
        self.log("DÉMARRAGE DU PIPELINE ETL")
        self.log("=" * 60)
        
        try:
            # EXTRACTION
            self.log("\n--- PHASE 1: EXTRACTION ---")
            df_capteurs = self.extraire_donnees_capteurs()
            df_mesures = self.extraire_mesures_recentes(heures=24)
            df_interventions = self.extraire_interventions()
            
            # TRANSFORMATION
            self.log("\n--- PHASE 2: TRANSFORMATION ---")
            df_capteurs_transformed = self.transformer_donnees_capteurs(df_capteurs)
            df_pollution = self.transformer_donnees_pollution(df_mesures)
            kpi = self.calculer_kpi(df_capteurs, df_mesures, df_interventions)
            
            # CHARGEMENT
            self.log("\n--- PHASE 3: CHARGEMENT ---")
            self.exporter_kpi_json(kpi)
            
            # Exporter les données transformées
            if not df_capteurs_transformed.empty:
                df_capteurs_transformed.to_csv('exports/capteurs_transformed.csv', index=False)
                self.log("✅ Capteurs exportés vers exports/capteurs_transformed.csv")
            
            if not df_pollution.empty:
                df_pollution.to_csv('exports/pollution_agregee.csv', index=False)
                self.log("✅ Pollution exportée vers exports/pollution_agregee.csv")
            
            self.log("\n" + "=" * 60)
            self.log("PIPELINE ETL TERMINÉ AVEC SUCCÈS")
            self.log("=" * 60)
            
            return {
                'success': True,
                'kpi': kpi,
                'logs': self.logs
            }
            
        except Exception as e:
            self.log(f"❌ ERREUR CRITIQUE: {e}", "ERROR")
            self.log("=" * 60)
            return {
                'success': False,
                'error': str(e),
                'logs': self.logs
            }
    
    def generer_rapport_execution(self):
        """Génère un rapport d'exécution"""
        rapport = {
            'debut': self.timestamp,
            'fin': datetime.now(),
            'duree': (datetime.now() - self.timestamp).total_seconds(),
            'logs': self.logs
        }
        
        print("\n" + "=" * 60)
        print("RAPPORT D'EXÉCUTION ETL")
        print("=" * 60)
        print(f"Début: {rapport['debut']}")
        print(f"Fin: {rapport['fin']}")
        print(f"Durée: {rapport['duree']:.2f} secondes")
        print(f"Nombre de logs: {len(rapport['logs'])}")
        print("=" * 60)
        
        return rapport

# Fonction principale
def main():
    """Point d'entrée principal"""
    etl = SmartCityETL()
    resultat = etl.executer_pipeline_complet()
    etl.generer_rapport_execution()
    
    if resultat['success']:
        print("\n✅ Pipeline ETL exécuté avec succès!")
        print(f"\n📊 KPIs:")
        print(f"  - Capteurs actifs: {resultat['kpi']['capteurs']['actifs']}/{resultat['kpi']['capteurs']['total']}")
        print(f"  - Taux de disponibilité: {resultat['kpi']['capteurs']['taux_disponibilite']}%")
        print(f"  - Mesures 24h: {resultat['kpi']['mesures']['dernieres_24h']}")
    else:
        print("\n❌ Le pipeline ETL a rencontré des erreurs")

if __name__ == "__main__":
    main()