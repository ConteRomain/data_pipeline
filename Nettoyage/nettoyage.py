import sys
from datetime import datetime
import pandas as pd

sys.path.append("..")

from Importation.import_and_diagnostic import charger_donnees

df_compteurs, df_incidents = charger_donnees()

## Nettoyage df_compteurs
# Suppression des doublons
avant = len(df_compteurs)
df_compteurs = df_compteurs.drop_duplicates()
print(f"Doublons supprimés : {avant - len(df_compteurs)}")

# Suppressions des lignes avec des valeurs invalides
masque_valide = df_compteurs["id_compteur"].astype(str).str.match(r"^LNK-\d{6}$", na=False)
avant = len(df_compteurs)
df_compteurs = df_compteurs[masque_valide].copy()
print(f"Lignes poubelle supprimées : {avant - len(df_compteurs)}")

# Dictionnaire des villes avec le bon nom
corrections_ville = {
    "MERIGNAC": "Mérignac", "merignac": "Mérignac", "Merrignac": "Mérignac",
    "BORDEAUX": "Bordeaux", "bordeaux": "Bordeaux", "Boradeaux": "Bordeaux",
    "PESSAC": "Pessac", "pessac": "Pessac", "Pesac": "Pessac",
    "TALENCE": "Talence", "talence": "Talence",
    "LIBOURNE": "Libourne", "libourne": "Libourne", "Libounre": "Libourne",
    "PERIGUEUX": "Périgueux", "perigueux": "Périgueux", "Périgeux": "Périgueux",
    "BERGERAC": "Bergerac", "bergerac": "Bergerac",
    "PAU": "Pau", "pau": "Pau",
    "BAYONNE": "Bayonne", "bayonne": "Bayonne", "Bayone": "Bayonne",
    "DAX": "Dax", "dax": "Dax",
    "AGEN": "Agen", "agen": "Agen",
    "MONT DE MARSAN": "Mont-de-Marsan", "mont-de-marsan": "Mont-de-Marsan",
    "Mont de Marsan": "Mont-de-Marsan",
}

# Suppressions des espaces
df_compteurs["ville"] = df_compteurs["ville"].str.strip()
# Corrections des noms de ville
df_compteurs["ville"] = df_compteurs["ville"].replace(corrections_ville)

# Vérification des villes uniques après nettoyage
print(df_compteurs["ville"].unique())

# Unifications des dates
def parser_date(date_str):
    if pd.isna(date_str):
        return pd.NaT
    date_str = str(date_str).strip()
    for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%d %b %Y"]:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return pd.NaT  # si aucun format ne marche

df_compteurs["date_releve"] = df_compteurs["date_releve"].apply(parser_date)

# Suppressions les lignes où la date n'a pas pu être parsée
df_compteurs = df_compteurs.dropna(subset=["date_releve"])

# Nettoyage des valeurs numériques
df_compteurs["consommation_kwh"] = pd.to_numeric(df_compteurs["consommation_kwh"], errors="coerce")
df_compteurs["puissance_kva"] = pd.to_numeric(df_compteurs["puissance_kva"], errors="coerce")

# Nettoyage des outliers
mediane = df_compteurs["consommation_kwh"].median()
seuil = 500  # >500 kWh semble irréaliste pour une consommation journalière

masque_outlier = (df_compteurs["consommation_kwh"] > seuil) | (df_compteurs["consommation_kwh"] < 0)
print(f"Outliers trouvés : {masque_outlier.sum()}")
df_compteurs.loc[masque_outlier, "consommation_kwh"] = mediane

# Remplissage des valeurs manquantes
# Numérique : remplacer NaN par la médiane
df_compteurs["consommation_kwh"] = df_compteurs["consommation_kwh"].fillna(mediane)
df_compteurs["puissance_kva"] = df_compteurs["puissance_kva"].fillna(df_compteurs["puissance_kva"].median())

# Texte : remplacer les valeurs vides et N/A par "Non renseigné"
for col in ["type_compteur", "segment_client", "option_tarifaire"]:
    masque = df_compteurs[col].astype(str).isin(["", "N/A", "NaN", "-", "nan", "None"])
    df_compteurs.loc[masque, col] = "Non renseigné"

# Texte : remplacer les vrais NaN restants
df_compteurs["type_compteur"] = df_compteurs["type_compteur"].fillna("Non renseigné")
df_compteurs["segment_client"] = df_compteurs["segment_client"].fillna("Non renseigné")

# Enrichissement des colonnes utiles
df_compteurs["mois"] = df_compteurs["date_releve"].dt.to_period("M").astype(str)
df_compteurs["saison"] = df_compteurs["date_releve"].dt.month.map({
    12: "Hiver",
    1: "Hiver",
    2: "Hiver",
    3: "Printemps",
    4: "Printemps",
    5: "Printemps",
    6: "Été",
    7: "Été",
    8: "Été",
    9: "Automne",
    10: "Automne",
    11: "Automne"
})

## Nettoyage df_incidents

# Suppressions des espaces dans les noms de villes
df_incidents["ville"] = df_incidents["ville"].str.strip()
# Corrections des noms de ville
df_incidents["ville"] = df_incidents["ville"].replace(corrections_ville)

# Corrections du champs "résolu"
def normaliser_resolu(val):
    val_str = str(val).strip().lower()
    if val_str in ["oui", "o", "1", "true"]:
        return "Oui"
    elif val_str in ["non", "n", "0", "false"]:
        return "Non"
    return "Non renseigné"

df_incidents["resolu"] = df_incidents["resolu"].apply(normaliser_resolu)
print(df_incidents["resolu"].value_counts())

# Remplissage des valeurs manquantes
df_incidents["duree_minutes"] = pd.to_numeric(df_incidents["duree_minutes"], errors="coerce")
df_incidents["clients_affectes"] = pd.to_numeric(df_incidents["clients_affectes"], errors="coerce")
df_incidents["duree_minutes"] = df_incidents["duree_minutes"].fillna(df_incidents["duree_minutes"].median())
df_incidents["clients_affectes"] = df_incidents["clients_affectes"].fillna(df_incidents["clients_affectes"].median())

# Remplissage des causes manquantes
masque_cause = df_incidents["cause"].astype(str).isin(["", "N/A", "NaN", "-", "nan", "None"])
df_incidents.loc[masque_cause, "cause"] = "Inconnue"
df_incidents["cause"] = df_incidents["cause"].fillna("Inconnue")
df_incidents["niveau_tension"] = df_incidents["niveau_tension"].fillna("Non renseigné")
# Dates et enrichissement incidents
df_incidents["date_incident"] = df_incidents["date_incident"].apply(parser_date)
df_incidents["mois"] = df_incidents["date_incident"].dt.to_period("M").astype(str)
df_incidents["saison"] = df_incidents["date_incident"].dt.month.map({
    12: "Hiver",
    1: "Hiver",
    2: "Hiver",
    3: "Printemps",
    4: "Printemps",
    5: "Printemps",
    6: "Été",
    7: "Été",
    8: "Été",
    9: "Automne",
    10: "Automne",
    11: "Automne"
})

# Exportations des fichiers nettoyés
import os
os.makedirs("data/clean", exist_ok=True)

df_compteurs.to_csv("data/clean/compteurs_linky_clean.csv", index=False)
df_incidents.to_csv("data/clean/incidents_reseau_clean.csv", index=False)
print(f"Compteurs : {len(df_compteurs)} lignes exportées")
print(f"Incidents : {len(df_incidents)} lignes exportées")
print(df_compteurs.isna().sum())
print(df_incidents.isna().sum())