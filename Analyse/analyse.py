import pandas as pd
import sqlite3

# Charger les CSV propres
df_compteurs = pd.read_csv("data/clean/compteurs_linky_clean.csv")
df_incidents = pd.read_csv("data/clean/incidents_reseau_clean.csv")

# Créer une base SQLite en mémoire et y insérer les données
conn = sqlite3.connect(":memory:")
df_compteurs.to_sql("compteurs", conn, index=False)
df_incidents.to_sql("incidents", conn, index=False)

## Requêtes SQL
def requete(conn, titre, sql):
    print(f"\n{'='*60}")
    print(f"  {titre}")
    print(f"{'='*60}")
    resultat = pd.read_sql_query(sql, conn)
    print(resultat.to_string(index=False))
    return resultat

# Consomation moyenne par ville
requete(conn, "Consommation moyenne par ville", """
    SELECT 
        ville,
        ROUND(AVG(consommation_kwh), 2) AS conso_moyenne,
        COUNT(*) AS nb_releves
    FROM compteurs
    GROUP BY ville
    ORDER BY conso_moyenne DESC
""")

#Impact des saisons sur la consommation
requete(conn, "Consommation par saison", """
    SELECT 
        saison,
        ROUND(AVG(consommation_kwh), 2) AS conso_moyenne,
        ROUND(MIN(consommation_kwh), 2) AS conso_min,
        ROUND(MAX(consommation_kwh), 2) AS conso_max
    FROM compteurs
    GROUP BY saison
    ORDER BY conso_moyenne DESC
""")

#Répartition des types de compteur par segment client
requete(conn, "Types de compteur par segment", """
    SELECT 
        segment_client,
        type_compteur,
        COUNT(*) AS nb_compteurs
    FROM compteurs
    GROUP BY segment_client, type_compteur
    ORDER BY segment_client, nb_compteurs DESC
""")

#Durée et impact des incidents par cause
requete(conn, "Incidents par cause", """
    SELECT 
        cause,
        COUNT(*) AS nb_incidents,
        ROUND(AVG(duree_minutes), 0) AS duree_moyenne_min,
        SUM(clients_affectes) AS clients_total
    FROM incidents
    GROUP BY cause
    ORDER BY nb_incidents DESC
""")

#Taux de résolution par ville
requete(conn, "Taux de résolution par ville", """
    SELECT 
        ville,
        COUNT(*) AS nb_incidents,
        SUM(CASE WHEN resolu = 'Oui' THEN 1 ELSE 0 END) AS resolus,
        ROUND(SUM(CASE WHEN resolu = 'Oui' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS taux_pct
    FROM incidents
    GROUP BY ville
    ORDER BY taux_pct ASC
""")

#Croisement consommation × incidents par ville
requete(conn, "Consommation vs Incidents par ville", """
    SELECT 
        c.ville,
        ROUND(AVG(c.consommation_kwh), 2) AS conso_moyenne,
        COALESCE(i.nb_incidents, 0) AS nb_incidents
    FROM compteurs c
    LEFT JOIN (
        SELECT ville, COUNT(*) AS nb_incidents
        FROM incidents
        GROUP BY ville
    ) i ON c.ville = i.ville
    GROUP BY c.ville
    ORDER BY nb_incidents DESC
""")

#Heures de pointe des incidents
requete(conn, "Heures de pointe des incidents", """
    SELECT 
        SUBSTR(heure_debut, 1, 2) AS tranche_horaire,
        COUNT(*) AS nb_incidents,
        ROUND(AVG(duree_minutes), 0) AS duree_moyenne
    FROM incidents
    GROUP BY tranche_horaire
    ORDER BY tranche_horaire
""")

conn.close()
