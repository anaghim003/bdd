"""
Module de génération automatique de rapports sur la qualité de l'air
pour la plateforme Smart City Analytics Neo-Sousse 2030
"""

from datetime import datetime, timedelta
import pandas as pd
from db import execute_query, get_zones_polluees
import os

class RapportAir:
    """Classe pour générer des rapports automatiques sur la qualité de l'air"""
    
    def __init__(self):
        self.date_rapport = datetime.now()
        self.seuils = {
            'bon': 35,
            'moyen': 55,
            'mauvais': 100
        }
        # Créer le dossier rapports s'il n'existe pas
        os.makedirs('rapports', exist_ok=True)
    
    def analyser_qualite_air(self):
        """Analyse la qualité de l'air et retourne un rapport"""
        df = get_zones_polluees()
        
        if df.empty:
            print("⚠️ Aucune donnée de pollution disponible")
            return None
        
        rapport = {
            'date': self.date_rapport.strftime("%Y-%m-%d %H:%M"),
            'zones_analysees': len(df),
            'alertes': [],
            'statistiques': {},
            'recommandations': []
        }
        
        # Calculer les statistiques
        rapport['statistiques'] = {
            'pollution_moyenne': float(df['pollution_moyenne'].mean()),
            'pollution_max': float(df['pollution_moyenne'].max()),
            'pollution_min': float(df['pollution_moyenne'].min()),
        }
        
        # Identifier les zones à problème
        for idx, row in df.iterrows():
            zone = row['localisation']
            pollution = row['pollution_moyenne']
            
            # Alerte pollution
            if pollution > self.seuils['mauvais']:
                rapport['alertes'].append({
                    'zone': zone,
                    'polluant': 'PM2.5',
                    'valeur': float(pollution),
                    'niveau': 'CRITIQUE',
                    'seuil': self.seuils['mauvais']
                })
            elif pollution > self.seuils['moyen']:
                rapport['alertes'].append({
                    'zone': zone,
                    'polluant': 'PM2.5',
                    'valeur': float(pollution),
                    'niveau': 'ATTENTION',
                    'seuil': self.seuils['moyen']
                })
        
        # Générer des recommandations
        rapport['recommandations'] = self.generer_recommandations(rapport)
        
        return rapport
    
    def generer_recommandations(self, rapport):
        """Génère des recommandations basées sur l'analyse"""
        recommandations = []
        
        stats = rapport['statistiques']
        
        if stats['pollution_moyenne'] > self.seuils['moyen']:
            recommandations.append({
                'type': 'PM2.5',
                'priorite': 'HAUTE',
                'action': 'Réduire le trafic routier dans les zones critiques',
                'description': 'Les particules fines dépassent les seuils recommandés'
            })
        
        if stats['pollution_max'] > self.seuils['mauvais']:
            recommandations.append({
                'type': 'ZONES_CRITIQUES',
                'priorite': 'CRITIQUE',
                'action': 'Renforcer la surveillance des zones les plus polluées',
                'description': f'Pollution maximale détectée: {stats["pollution_max"]:.1f} µg/m³'
            })
        
        if len(rapport['alertes']) > 3:
            recommandations.append({
                'type': 'GENERAL',
                'priorite': 'CRITIQUE',
                'action': 'Déclencher le plan d\'urgence qualité de l\'air',
                'description': f'{len(rapport["alertes"])} alertes actives détectées'
            })
        
        if len(recommandations) == 0:
            recommandations.append({
                'type': 'GENERAL',
                'priorite': 'INFO',
                'action': 'Maintenir la surveillance actuelle',
                'description': 'La qualité de l\'air est satisfaisante'
            })
        
        return recommandations
    
    def generer_html(self, rapport):
        """Génère un rapport HTML formaté"""
        if not rapport:
            return "<p>Aucune donnée disponible pour générer le rapport</p>"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px;
                    margin: 0;
                }}
                .container {{
                    max-width: 900px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 15px;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                    overflow: hidden;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 40px;
                    text-align: center;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 32px;
                    font-weight: 700;
                }}
                .header p {{
                    margin: 10px 0 0 0;
                    opacity: 0.9;
                    font-size: 16px;
                }}
                .content {{
                    padding: 40px;
                }}
                .section {{
                    margin-bottom: 40px;
                }}
                .section h2 {{
                    color: #667eea;
                    border-bottom: 3px solid #667eea;
                    padding-bottom: 10px;
                    margin-bottom: 20px;
                    font-size: 24px;
                }}
                .stats-grid {{
                    display: grid;
                    grid-template-columns: repeat(3, 1fr);
                    gap: 20px;
                    margin-top: 20px;
                }}
                .stat-card {{
                    background: linear-gradient(135deg, #f7f7f7 0%, #e9ecef 100%);
                    padding: 25px;
                    border-radius: 12px;
                    border-left: 5px solid #667eea;
                    transition: transform 0.2s;
                }}
                .stat-card:hover {{
                    transform: translateY(-5px);
                    box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
                }}
                .stat-card h3 {{
                    margin: 0 0 10px 0;
                    font-size: 14px;
                    color: #666;
                    text-transform: uppercase;
                    letter-spacing: 1px;
                }}
                .stat-card p {{
                    margin: 0;
                    font-size: 32px;
                    font-weight: bold;
                    color: #667eea;
                }}
                .stat-card span {{
                    font-size: 14px;
                    color: #999;
                }}
                .alerte {{
                    background: #fee;
                    border-left: 5px solid #e53e3e;
                    padding: 20px;
                    margin: 15px 0;
                    border-radius: 8px;
                    transition: transform 0.2s;
                }}
                .alerte:hover {{
                    transform: translateX(5px);
                }}
                .alerte-critique {{
                    background: #ffe5e5;
                    border-color: #c53030;
                }}
                .alerte-attention {{
                    background: #fff3cd;
                    border-color: #f59e0b;
                }}
                .recommandation {{
                    background: #e6fffa;
                    border-left: 5px solid #38b2ac;
                    padding: 20px;
                    margin: 15px 0;
                    border-radius: 8px;
                }}
                .priorite-haute {{
                    color: #c53030;
                    font-weight: bold;
                }}
                .priorite-critique {{
                    color: #9b2c2c;
                    font-weight: bold;
                }}
                .priorite-info {{
                    color: #2c7a7b;
                    font-weight: bold;
                }}
                .footer {{
                    background: #f7f7f7;
                    padding: 30px;
                    text-align: center;
                    color: #666;
                    border-top: 1px solid #e0e0e0;
                }}
                .badge {{
                    display: inline-block;
                    padding: 5px 12px;
                    border-radius: 20px;
                    font-size: 12px;
                    font-weight: bold;
                    margin-left: 10px;
                }}
                .badge-success {{
                    background: #d4edda;
                    color: #155724;
                }}
                .badge-warning {{
                    background: #fff3cd;
                    color: #856404;
                }}
                .badge-danger {{
                    background: #f8d7da;
                    color: #721c24;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🌆 Rapport Qualité de l'Air</h1>
                    <p>Neo-Sousse 2030 - Smart City Analytics Platform</p>
                    <p><strong>Généré le {rapport['date']}</strong></p>
                </div>
                
                <div class="content">
                    <!-- Statistiques générales -->
                    <div class="section">
                        <h2>📊 Statistiques Générales</h2>
                        <p><strong>Zones analysées:</strong> {rapport['zones_analysees']} <span class="badge badge-success">ACTIF</span></p>
                        
                        <div class="stats-grid">
                            <div class="stat-card">
                                <h3>Pollution Moyenne</h3>
                                <p>{rapport['statistiques']['pollution_moyenne']:.1f} <span>µg/m³</span></p>
                            </div>
                            <div class="stat-card">
                                <h3>Pollution Maximum</h3>
                                <p>{rapport['statistiques']['pollution_max']:.1f} <span>µg/m³</span></p>
                            </div>
                            <div class="stat-card">
                                <h3>Pollution Minimum</h3>
                                <p>{rapport['statistiques']['pollution_min']:.1f} <span>µg/m³</span></p>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Alertes -->
                    <div class="section">
                        <h2>⚠️ Alertes Actives ({len(rapport['alertes'])})</h2>
        """
        
        if rapport['alertes']:
            for alerte in rapport['alertes']:
                classe = 'alerte-critique' if alerte['niveau'] == 'CRITIQUE' else 'alerte-attention'
                html += f"""
                        <div class="alerte {classe}">
                            <strong>📍 {alerte['zone']}</strong> - {alerte['polluant']}<br>
                            Valeur mesurée: <strong>{alerte['valeur']:.1f} µg/m³</strong> 
                            (Seuil: {alerte['seuil']} µg/m³) - 
                            <span class="priorite-{alerte['niveau'].lower()}">{alerte['niveau']}</span>
                        </div>
                """
        else:
            html += """
                        <div style="background: #d4edda; padding: 20px; border-radius: 8px; border-left: 5px solid #28a745;">
                            <p style="color: #155724; margin: 0; font-size: 16px;">
                                ✅ <strong>Aucune alerte active.</strong> La qualité de l'air est satisfaisante dans toutes les zones surveillées.
                            </p>
                        </div>
            """
        
        html += """
                    </div>
                    
                    <!-- Recommandations -->
                    <div class="section">
                        <h2>💡 Recommandations</h2>
        """
        
        if rapport['recommandations']:
            for reco in rapport['recommandations']:
                html += f"""
                        <div class="recommandation">
                            <strong class="priorite-{reco['priorite'].lower()}">
                                [{reco['priorite']}] {reco['action']}
                            </strong><br>
                            <span style="color: #666; font-size: 14px;">{reco['description']}</span>
                        </div>
                """
        else:
            html += """
                        <p>Aucune recommandation particulière pour le moment.</p>
            """
        
        html += f"""
                    </div>
                </div>
                
                <div class="footer">
                    <p style="margin: 0; font-size: 16px; font-weight: bold;">© 2025 Neo-Sousse 2030</p>
                    <p style="margin: 5px 0;">ENIS - École Nationale d'Ingénieurs de Sousse</p>
                    <p style="font-size: 12px; color: #999; margin-top: 15px;">
                        Ce rapport est généré automatiquement par le système Smart City Analytics<br>
                        Pour plus d'informations, contactez: contact@neosousse.tn
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def sauvegarder_rapport(self, rapport, format='html'):
        """Sauvegarde le rapport dans un fichier"""
        if not rapport:
            print("❌ Aucun rapport à sauvegarder")
            return None
        
        timestamp = self.date_rapport.strftime("%Y%m%d_%H%M%S")
        filename = f"rapports/rapport_air_{timestamp}.html"
        
        html_content = self.generer_html(rapport)
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"✅ Rapport sauvegardé: {filename}")
            return filename
        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde: {e}")
            return None
    
    def generer_rapport_complet(self, sauvegarder=True):
        """Génère un rapport complet et le sauvegarde"""
        print("🔄 Génération du rapport en cours...")
        
        rapport = self.analyser_qualite_air()
        
        if not rapport:
            print("❌ Impossible de générer le rapport")
            return None, None
        
        print(f"✅ Analyse terminée: {rapport['zones_analysees']} zones analysées")
        print(f"⚠️  {len(rapport['alertes'])} alerte(s) détectée(s)")
        print(f"💡 {len(rapport['recommandations'])} recommandation(s) générée(s)")
        
        if sauvegarder:
            filename = self.sauvegarder_rapport(rapport)
            return rapport, filename
        
        return rapport, None

# Fonction principale pour exécution en ligne de commande
def main():
    """Fonction principale pour générer un rapport"""
    print("=" * 60)
    print("SYSTÈME DE GÉNÉRATION DE RAPPORTS - NEO-SOUSSE 2030")
    print("=" * 60)
    print()
    
    generateur = RapportAir()
    rapport, fichier = generateur.generer_rapport_complet(sauvegarder=True)
    
    if rapport:
        print()
        print("📊 RÉSUMÉ DU RAPPORT:")
        print(f"  - Pollution moyenne: {rapport['statistiques']['pollution_moyenne']:.1f} µg/m³")
        print(f"  - Pollution max: {rapport['statistiques']['pollution_max']:.1f} µg/m³")
        print(f"  - Alertes: {len(rapport['alertes'])}")
        print(f"  - Recommandations: {len(rapport['recommandations'])}")
        
        if fichier:
            print(f"\n📄 Rapport sauvegardé dans: {fichier}")
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    main()