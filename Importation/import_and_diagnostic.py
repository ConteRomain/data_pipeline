import pandas as pd


def charger_donnees():
    df_compteurs = pd.read_csv("data/brut/compteurs_linky_brut.csv")
    df_incidents = pd.read_csv("data/brut/incidents_reseau_brut.csv")
    return df_compteurs, df_incidents

def diagnostic(df_compteurs, df_incidents):
    # Exploration df_compteurs
    print(df_compteurs.shape)
    print(df_compteurs.head(10))
    print(df_compteurs.info())
    print(df_compteurs["consommation_kwh"].describe())

    # Exploration df_incidents
    print(df_incidents.shape)
    print(df_incidents.head(10))
    print(df_incidents.info())

    # Vérification des doublons
    print("Doublons compteurs :", df_compteurs.duplicated().sum())
    print("Doublons incidents :", df_incidents.duplicated().sum())
    # Vérification des valeurs manquantes
    print("valeurs manquantes compteurs:", df_compteurs.isna().sum())
    print("valeurs manquantes incidents:", df_incidents.isna().sum())

    # Valeurs étranges (N/A, -, vide...)
    for col in df_compteurs.columns:
        bizarre = df_compteurs[col].astype(str).isin(["", "N/A", "NaN", "-", "None"])
        if bizarre.sum() > 0:
            print(f"  {col} : {bizarre.sum()} valeurs étranges compteurs")

    for col in df_incidents.columns:
        bizarre = df_incidents[col].astype(str).isin(["", "N/A", "NaN", "-", "None"])
        if bizarre.sum() > 0:
            print(f"  {col} : {bizarre.sum()} valeurs étranges incidents")


    #Villes uniques
    print(df_compteurs["ville"].unique())
    print(df_incidents["ville"].unique())

if __name__ == "__main__":
    df_compteurs, df_incidents = charger_donnees()
    diagnostic(df_compteurs, df_incidents)
