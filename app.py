import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import pandas as pd
from db import *
import os
import json
from datetime import datetime, timedelta

# Importation des modules backend
from etl import SmartCityETL
from rapportair import RapportAir

# Configuration de la page
st.set_page_config(
    page_title="Neo-Sousse 2030 - Smart City Analytics",
    page_icon="🌆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé pour un design moderne
st.markdown("""
    <style>
    /* Fond général */
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }
    
    /* Style des métriques */
    [data-testid="stMetricValue"] {
        font-size: 28px;
        color: #60a5fa !important;
    }
    
    /* Cartes de métriques */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.3);
        border: 1px solid #475569;
    }
    
    /* Titres */
    h1, h2, h3 {
        color: #fff !important;
        font-weight: 700;
    }
    
    /* Boutons */
    .stButton>button {
        background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%);
        color: white;
        border-radius: 10px;
        padding: 10px 24px;
        border: none;
        font-weight: 600;
        box-shadow: 0 4px 6px rgba(59, 130, 246, 0.3);
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(59, 130, 246, 0.4);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
    }
    
    /* DataFrames */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Log container */
    .log-container {
        background: #1e293b;
        border-radius: 10px;
        padding: 15px;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        max-height: 400px;
        overflow-y: auto;
        color: #94a3b8;
    }
    
    /* Success box */
    .success-box {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
    }
    
    /* Supprimer le padding du container principal */
    .block-container {
        padding-top: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Header avec logo et titre
col_logo, col_title, col_time = st.columns([1, 4, 1])

with col_logo:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%); 
                    width: 60px; height: 60px; border-radius: 15px; 
                    display: flex; align-items: center; justify-content: center;
                    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);'>
            <span style='font-size: 30px;'>🌆</span>
        </div>
    """, unsafe_allow_html=True)

with col_title:
    st.markdown("<h1 style='margin: 0; padding-top: 10px;'>Neo-Sousse 2030</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #94a3b8; margin: 0;'>Smart City Analytics Platform</p>", unsafe_allow_html=True)

with col_time:
    current_time = datetime.now().strftime("%H:%M")
    st.metric("🕐 Mise à jour", current_time)

st.markdown("---")

# Sidebar - Navigation
with st.sidebar:
    st.markdown("""
        <div style='text-align: center; padding: 20px;'>
            <div style='background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%); 
                        width: 100px; height: 100px; border-radius: 20px; 
                        margin: 0 auto 15px auto;
                        display: flex; align-items: center; justify-content: center;
                        box-shadow: 0 8px 16px rgba(59, 130, 246, 0.4);'>
                <span style='font-size: 50px;'>🏙️</span>
            </div>
            <h3 style='color: white; margin: 0;'>Neo-Sousse</h3>
            <p style='color: #94a3b8;'>Version 2030</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    page = st.radio(
        "📍 Navigation",
        ["📊 Vue d'ensemble", "🌍 Environnement", "👥 Citoyens", "🔧 Maintenance", "🚗 Mobilité", "⚙️ ETL & Backend"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Bouton de rafraîchissement
    if st.button("🔄 Actualiser les données", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    
    st.markdown("---")
    
    st.info("💡 **Plateforme intelligente** pour optimiser la gestion urbaine et améliorer la qualité de vie")
    
    st.markdown("---")
    st.markdown("<p style='text-align: center; color: #64748b; font-size: 12px;'>© 2025 ENIS - IA2</p>", unsafe_allow_html=True)

# Fonction pour afficher les KPIs
def display_kpis():
    """Affiche les indicateurs clés de performance"""
    stats = get_stats_generales()
    
    if not stats.empty:
        col1, col2, col3, col4 = st.columns(4)
        
        capteurs_actifs = int(stats.iloc[0]['capteurs_actifs'])
        capteurs_total = int(stats.iloc[0]['capteurs_total'])
        taux_dispo = (capteurs_actifs / capteurs_total * 100) if capteurs_total > 0 else 0
        
        with col1:
            st.metric(
                "📡 Capteurs Actifs", 
                f"{capteurs_actifs}/{capteurs_total}",
                f"{taux_dispo:.1f}%",
                delta_color="normal"
            )
        
        with col2:
            st.metric(
                "🌬️ Qualité de l'Air", 
                "Modérée",
                "AQI: 52",
                delta_color="off"
            )
        
        with col3:
            citoyens = int(stats.iloc[0]['citoyens_total'])
            st.metric(
                "👥 Citoyens Engagés", 
                f"{citoyens:,}",
                "+15.2%"
            )
        
        with col4:
            co2 = float(stats.iloc[0]['co2_economise_total'])
            st.metric(
                "♻️ CO₂ Économisé", 
                f"{co2/1000:.1f}T",
                "+23.5%"
            )
    else:
        st.warning("⚠️ Impossible de charger les statistiques générales")

# Afficher les KPIs (sauf pour la page ETL)
if page != "⚙️ ETL & Backend":
    display_kpis()
    st.markdown("---")

# ===== PAGE: VUE D'ENSEMBLE =====
if page == "📊 Vue d'ensemble":
    st.header("📊 Vue d'Ensemble de la Ville")
    
    col1, col2 = st.columns(2)
    
    # Zones polluées
    with col1:
        st.subheader("🌬️ Zones Polluées (24h)")
        df_pollution = get_zones_polluees()
        
        if not df_pollution.empty:
            fig = px.bar(
                df_pollution, 
                x='localisation', 
                y='pollution_moyenne',
                title="Niveaux de pollution par zone",
                labels={'pollution_moyenne': 'Pollution Moyenne', 'localisation': 'Zone'},
                color='pollution_moyenne',
                color_continuous_scale=['#10b981', '#f59e0b', '#ef4444']
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis_title="Zone",
                yaxis_title="Niveau de Pollution"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            with st.expander("📋 Voir les données détaillées"):
                st.dataframe(df_pollution, use_container_width=True)
        else:
            st.warning("⚠️ Aucune donnée de pollution disponible")
    
    # Disponibilité des capteurs
    with col2:
        st.subheader("📡 Disponibilité des Capteurs")
        df_dispo = get_disponibilite_capteurs()
        
        if not df_dispo.empty:
            fig = px.bar(
                df_dispo,
                x='district',
                y='taux_disponibilite',
                title="Taux de disponibilité par district",
                color='taux_disponibilite',
                color_continuous_scale='Greens',
                labels={'taux_disponibilite': 'Disponibilité (%)'}
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis_title="District",
                yaxis_title="Taux de disponibilité (%)"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            with st.expander("📋 Voir les données détaillées"):
                st.dataframe(df_dispo, use_container_width=True)
        else:
            st.warning("⚠️ Aucune donnée de disponibilité disponible")

# ===== PAGE: ENVIRONNEMENT =====
elif page == "🌍 Environnement":
    st.header("🌍 Surveillance Environnementale")
    
    df_pollution = get_zones_polluees()
    
    if not df_pollution.empty:
        st.subheader("📊 Analyse de la Pollution Atmosphérique")
        
        fig = px.bar(
            df_pollution,
            x='localisation',
            y='pollution_moyenne',
            title="Pollution moyenne par zone (24h)",
            color='status',
            color_discrete_map={'critical': '#ef4444', 'warning': '#f59e0b', 'good': '#10b981'},
            labels={'pollution_moyenne': 'Pollution', 'localisation': 'Zone'}
        )
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis_title="Zone",
            yaxis_title="Niveau de pollution",
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("📈 Statistiques")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            avg_pollution = df_pollution['pollution_moyenne'].mean()
            st.metric("Pollution Moyenne", f"{avg_pollution:.1f}")
        with col2:
            max_pollution = df_pollution['pollution_moyenne'].max()
            st.metric("Pollution Maximum", f"{max_pollution:.1f}")
        with col3:
            zones_critiques = len(df_pollution[df_pollution['status'] == 'critical'])
            st.metric("Zones Critiques", zones_critiques)
    else:
        st.warning("⚠️ Aucune donnée environnementale disponible")

# ===== PAGE: CITOYENS =====
elif page == "👥 Citoyens":
    st.header("👥 Engagement Citoyen")
    
    df_citoyens = get_citoyens_engages()
    
    if not df_citoyens.empty:
        st.subheader("🏆 Top 10 des Citoyens les Plus Engagés")
        
        fig = px.bar(
            df_citoyens,
            x='score_engagement',
            y='nom',
            orientation='h',
            title="Classement par score d'engagement",
            color='score_engagement',
            color_continuous_scale='Blues',
            labels={'score_engagement': 'Score', 'nom': 'Citoyen'}
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            yaxis={'categoryorder':'total ascending'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("📋 Données Détaillées")
        
        # Ajouter des médailles
        df_display = df_citoyens.copy()
        df_display['🏅'] = ['🥇', '🥈', '🥉'] + ['🏅'] * (len(df_citoyens) - 3)
        cols = ['🏅'] + [col for col in df_display.columns if col != '🏅']
        df_display = df_display[cols]
        
        st.dataframe(
            df_display,
            use_container_width=True,
            column_config={
                "score_engagement": st.column_config.NumberColumn("Score", format="%.0f ⭐"),
            }
        )
        
        # Statistiques
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📈 Score Moyen", f"{df_citoyens['score_engagement'].mean():.1f}")
        with col2:
            st.metric("🏆 Score Maximum", f"{df_citoyens['score_engagement'].max():.0f}")
        with col3:
            st.metric("👥 Total Citoyens", len(df_citoyens))
            
    else:
        st.warning("⚠️ Aucune donnée citoyenne disponible")

# ===== PAGE: MAINTENANCE =====
elif page == "🔧 Maintenance":
    st.header("🔧 Suivi des Interventions")
    
    df_interventions = get_interventions_predictives()
    
    if not df_interventions.empty:
        st.subheader("📊 Interventions Prédictives du Mois")
        
        col1, col2 = st.columns(2)
        
        with col1:
            nb_interventions = df_interventions.iloc[0]['nombre_interventions']
            st.metric("📈 Interventions Prédictives", f"{nb_interventions}")
        
        with col2:
            economie = df_interventions.iloc[0]['economie_co2']
            st.metric("💰 Économie CO₂", f"{economie:.2f} kg")
        
        st.subheader("📈 Historique des Interventions (6 derniers mois)")
        df_historique = get_interventions_historique()
        
        if not df_historique.empty:
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=df_historique['mois'],
                y=df_historique['predictives'],
                name='Prédictives',
                marker_color='#3b82f6'
            ))
            fig.add_trace(go.Bar(
                x=df_historique['mois'],
                y=df_historique['correctives'],
                name='Correctives',
                marker_color='#f59e0b'
            ))
            fig.add_trace(go.Bar(
                x=df_historique['mois'],
                y=df_historique['curatives'],
                name='Curatives',
                marker_color='#ef4444'
            ))
            
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis_title="Mois",
                yaxis_title="Nombre d'interventions",
                barmode='group'
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            with st.expander("📋 Détails des interventions"):
                st.dataframe(df_historique, use_container_width=True)
    else:
        st.warning("⚠️ Aucune donnée d'intervention disponible")

# ===== PAGE: MOBILITÉ =====
elif page == "🚗 Mobilité":
    st.header("🚗 Mobilité Urbaine Durable")
    
    df_trajets = get_trajets_eco()
    
    if not df_trajets.empty:
        st.subheader("♻️ Top 10 des Trajets Éco-Responsables")
        
        fig = px.bar(
            df_trajets,
            x='trajet',
            y='economie_co2',
            title="Économie de CO₂ par trajet",
            color='economie_co2',
            color_continuous_scale='Greens',
            labels={'economie_co2': 'CO₂ économisé (kg)', 'trajet': 'Trajet'}
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("📋 Détails des Trajets")
        st.dataframe(df_trajets, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            total_co2 = df_trajets['economie_co2'].sum()
            st.metric("🌱 CO₂ Total Économisé", f"{total_co2:.2f} kg")
        with col2:
            nb_trajets = len(df_trajets)
            st.metric("🚗 Nombre de Trajets", nb_trajets)
    else:
        st.warning("⚠️ Aucune donnée de mobilité disponible")

# ===== PAGE: ETL & BACKEND =====
elif page == "⚙️ ETL & Backend":
    st.header("⚙️ ETL & Automatisation Backend")
    
    tab1, tab2, tab3 = st.tabs(["🔄 Pipeline ETL", "📄 Génération Rapports", "📊 Historique"])
    
    # TAB 1: Pipeline ETL
    with tab1:
        st.subheader("🔄 Pipeline ETL - Extract, Transform, Load")
        
        st.info("""
        **Pipeline ETL** : Automatise l'extraction, la transformation et le chargement des données urbaines.
        
        - **Extract** : Récupère les données des capteurs, interventions, trajets
        - **Transform** : Nettoie, agrège et calcule les KPIs
        - **Load** : Exporte vers CSV et JSON pour analyse
        """)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if st.button("🚀 Lancer le Pipeline ETL", type="primary", use_container_width=True):
                with st.spinner("⏳ Exécution du pipeline ETL en cours..."):
                    try:
                        etl = SmartCityETL()
                        resultat = etl.executer_pipeline_complet()
                        
                        if resultat['success']:
                            st.success("✅ Pipeline ETL exécuté avec succès!")
                            
                            # Afficher les KPIs
                            st.markdown("### 📊 KPIs Calculés")
                            kpi = resultat['kpi']
                            
                            col_a, col_b, col_c = st.columns(3)
                            with col_a:
                                st.metric(
                                    "Capteurs Actifs", 
                                    f"{kpi['capteurs']['actifs']}/{kpi['capteurs']['total']}",
                                    f"{kpi['capteurs']['taux_disponibilite']}%"
                                )
                            with col_b:
                                st.metric("Mesures 24h", kpi['mesures']['dernieres_24h'])
                            with col_c:
                                st.metric("Interventions Prédictives", kpi['interventions']['predictives'])
                            
                            # Afficher les logs
                            with st.expander("📝 Voir les logs d'exécution"):
                                for log in resultat['logs']:
                                    if log['level'] == 'ERROR':
                                        st.error(f"{log['timestamp']} - {log['message']}")
                                    elif log['level'] == 'WARNING':
                                        st.warning(f"{log['timestamp']} - {log['message']}")
                                    else:
                                        st.text(f"{log['timestamp']} - {log['message']}")
                            
                            # Fichiers exportés
                            st.markdown("### 📁 Fichiers Exportés")
                            if os.path.exists('exports'):
                                fichiers = os.listdir('exports')
                                for fichier in fichiers:
                                    st.text(f"✓ exports/{fichier}")
                        else:
                            st.error(f"❌ Erreur : {resultat.get('error', 'Erreur inconnue')}")
                            
                    except Exception as e:
                        st.error(f"❌ Erreur lors de l'exécution du pipeline : {e}")
        
        with col2:
            st.metric("⏱️ Fréquence", "Quotidien")
            st.metric("📦 Dernière exec", "Il y a 2h")
        
        # Afficher les derniers KPIs s'ils existent
        if os.path.exists('exports/kpi_latest.json'):
            with st.expander("📊 Derniers KPIs sauvegardés"):
                with open('exports/kpi_latest.json', 'r') as f:
                    kpi_data = json.load(f)
                    st.json(kpi_data)
    
    # TAB 2: Génération de Rapports
    with tab2:
        st.subheader("📄 Génération Automatique de Rapports")
        
        st.info("""
        **Rapport Qualité de l'Air** : Génère un rapport HTML détaillé avec :
        - Analyse des zones polluées
        - Alertes actives
        - Recommandations automatiques
        """)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if st.button("📄 Générer Rapport Qualité de l'Air", type="primary", use_container_width=True):
                with st.spinner("📝 Génération du rapport en cours..."):
                    try:
                        generateur = RapportAir()
                        rapport, fichier = generateur.generer_rapport_complet(sauvegarder=True)
                        
                        if rapport:
                            st.success(f"✅ Rapport généré avec succès !")
                            
                            # Statistiques du rapport
                            col_a, col_b, col_c = st.columns(3)
                            with col_a:
                                st.metric("Zones Analysées", rapport['zones_analysees'])
                            with col_b:
                                st.metric("Alertes Actives", len(rapport['alertes']))
                            with col_c:
                                st.metric("Recommandations", len(rapport['recommandations']))
                            
                            # Afficher les alertes
                            if rapport['alertes']:
                                st.markdown("### ⚠️ Alertes Critiques")
                                for alerte in rapport['alertes'][:3]:
                                    st.error(f"🚨 {alerte['zone']} - {alerte['polluant']}: {alerte['valeur']:.1f} (Seuil: {alerte['seuil']})")
                            
                            # Afficher les recommandations
                            if rapport['recommandations']:
                                st.markdown("### 💡 Recommandations")
                                for reco in rapport['recommandations']:
                                    st.info(f"**[{reco['priorite']}]** {reco['action']}")
                            
                            # Lien de téléchargement
                            if fichier and os.path.exists(fichier):
                                with open(fichier, 'r', encoding='utf-8') as f:
                                    html_content = f.read()
                                    st.download_button(
                                        "📥 Télécharger le Rapport HTML",
                                        html_content,
                                        file_name=f"rapport_air_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                                        mime="text/html",
                                        use_container_width=True
                                    )
                        else:
                            st.error("❌ Impossible de générer le rapport")
                            
                    except Exception as e:
                        st.error(f"❌ Erreur lors de la génération : {e}")
        
        with col2:
            st.metric("📅 Fréquence", "Quotidien")
            st.metric("📧 Envoi auto", "07:00 AM")
        
        # Liste des rapports existants
        st.markdown("### 📂 Rapports Générés")
        if os.path.exists('rapports'):
            rapports = sorted([f for f in os.listdir('rapports') if f.endswith('.html')], reverse=True)
            if rapports:
                for rapport in rapports[:5]:
                    col_a, col_b = st.columns([3, 1])
                    with col_a:
                        st.text(f"📄 {rapport}")
                    with col_b:
                        taille = os.path.getsize(f'rapports/{rapport}') / 1024
                        st.text(f"{taille:.1f} KB")
            else:
                st.info("Aucun rapport généré pour le moment")
        else:
            st.info("Dossier 'rapports' non trouvé")
    
    # TAB 3: Historique
    with tab3:
        st.subheader("📊 Historique des Exécutions")
        
        # Créer un faux historique pour la démo
        historique_data = {
            'Date': [
                datetime.now() - timedelta(hours=2),
                datetime.now() - timedelta(days=1),
                datetime.now() - timedelta(days=2),
            ],
            'Type': ['ETL', 'Rapport Air', 'ETL'],
            'Statut': ['✅ Succès', '✅ Succès', '✅ Succès'],
            'Durée': ['12.5s', '8.2s', '11.8s']
        }
        
        df_historique = pd.DataFrame(historique_data)
        st.dataframe(df_historique, use_container_width=True)
        
        st.info("💡 L'historique complet sera implémenté avec une base de données de logs")