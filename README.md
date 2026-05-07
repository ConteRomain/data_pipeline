# 📊 Pipeline Data Enedis - Compteurs Linky & Incidents Réseau
# Projet Personnel non Réaliste
Un projet complet de pipeline data réalisé en **Python**, combinant nettoyage, analyse et visualisation des données d'Enedis.

## 🎯 Objectif

Transformer des données brutes (compteurs Linky et incidents réseau) en insights actionnables via :
1. **Import et diagnostic** des données brutes
2. **Nettoyage** des données en Python
3. **Analyse** en SQL
4. **Visualisation** dans Power BI

---

## 📁 Structure du Projet

```
projet_enedis/
├── README.md                          # Ce fichier
├── Guide pipeline Enedis Power BI.md  # Documentation détaillée du pipeline
│
├── Data/
│   ├── brut/                          # Données brutes (fichiers source)
│   │   ├── compteurs_linky_brut.csv       # ~2 080 relevés de compteurs
│   │   └── incidents_reseau_brut.csv      # ~600 incidents réseau
│   │
│   └── clean/                         # Données nettoyées (générées)
│       ├── compteurs_linky_clean.csv
│       └── incidents_reseau_clean.csv
│
├── Importation/
│   └── import_and_diagnostic.py       # Charge et explore les données brutes
│
├── Nettoyage/
│   └── nettoyage.py                   # Nettoie les données (doublons, formats, villes...)
│
└── Analyse/
    └── analyse.py                     # Analyse en SQL : tendances, anomalies, patterns
```

---

## 📋 Données Sources

### `compteurs_linky_brut.csv`
- **2 080 relevés** de consommation électrique
- **Problèmes** : Doublons, dates en 5 formats, villes incohérentes, outliers, valeurs manquantes

### `incidents_reseau_brut.csv`
- **600 incidents** sur le réseau Enedis
- **Problèmes** : Champ "résolu" en 10 formats, villes mal écrites, valeurs manquantes

---

## 🚀 Installation & Configuration

### Prérequis
- Python 3.8+
- pip (gestionnaire de paquets Python)

### Dépendances
```bash
pip install pandas numpy
```

### Setup
```bash
# 1. Cloner/télécharger le projet
cd projet_enedis

# 2. Installer les dépendances
pip install -r requirements.txt  # si le fichier existe

# 3. Vérifier que les données brutes sont en place
ls Data/brut/
```

---

## 🔄 Pipeline d'Exécution

### Étape 1️⃣ : Import & Diagnostic
```bash
cd Importation
python import_and_diagnostic.py
```

**Résultat** : Rapport de diagnostic (dimensions, types, doublons, valeurs manquantes, anomalies)

**Module** : `import_and_diagnostic.py`
- `charger_donnees()` : Charge les CSV bruts
- `diagnostic()` : Explore les données et identifie les problèmes

---

### Étape 2️⃣ : Nettoyage
```bash
cd ../Nettoyage
python nettoyage.py
```

**Résultat** : Fichiers `Data/clean/` prêts pour l'analyse

**Transformations appliquées** :
- ✅ Suppression des doublons
- ✅ Suppression des lignes invalides (IDs mal formatés)
- ✅ Standardisation des noms de villes (MERIGNAC → Mérignac)
- ✅ Unification des formats de dates
- ✅ Nettoyage du champ "résolu" (Yes/No/Oui/Non)
- ✅ Gestion des valeurs manquantes et outliers
- ✅ Détection et traitement des anomalies

---

### Étape 3️⃣ : Analyse
```bash
cd ../Analyse
python analyse.py
```

**Résultat** : 7 analyses SQL principales affichées en console

**Analyses effectuées** :
1. **Consommation moyenne par ville** (TOP consommateurs)
2. **Impact des saisons** (hiver vs été)
3. **Types de compteur par segment client** (résidentiel, professionnel...)
4. **Distribution des incidents par type** (panne, congestion, incident réseau...)
5. **Analyse temporelle** des incidents
6. **Corrélation** consommation/incidents
7. **Outliers** et anomalies détectées

---

## 📊 Visualisation Power BI

Les données nettoyées (`Data/clean/*.csv`) sont prêtes à être importées dans Power BI pour créer des dashboards interactifs.

**Sources de données** :
- `compteurs_linky_clean.csv`
- `incidents_reseau_clean.csv`

---

## 📝 Détails Techniques

### Formats de Données Nettoyées

#### `compteurs_linky_clean.csv`
| Colonne | Type | Description |
|---------|------|-------------|
| `id_compteur` | string | ID unique au format LNK-XXXXXX |
| `date_releve` | datetime | Date standardisée YYYY-MM-DD |
| `consommation_kwh` | float | Consommation en kWh |
| `ville` | string | Ville standardisée |
| `type_compteur` | string | Type de compteur |
| `segment_client` | string | Segment (résidentiel, commercial...) |
| `saison` | string | Hiver, Printemps, Été, Automne |

#### `incidents_reseau_clean.csv`
| Colonne | Type | Description |
|---------|------|-------------|
| `id_incident` | string | ID unique |
| `date_incident` | datetime | Date de l'incident |
| `type_incident` | string | Type (panne, congestion...) |
| `ville` | string | Ville standardisée |
| `resolu` | boolean | True/False |
| `duree_minutes` | int | Durée de l'incident |
| `impact_nb_clients` | int | Nombre de clients impactés |

---

## ⚙️ Configuration & Personnalisation

### Corriger les correspondances de villes
Modifiez le dictionnaire dans `Nettoyage/nettoyage.py` :
```python
corrections_ville = {
    "MERIGNAC": "Mérignac",
    "merignac": "Mérignac",
    # Ajouter vos correspondances...
}
```

### Ajuster le traitement des outliers
Dans `Nettoyage/nettoyage.py`, modifiez les seuils :
```python
Q1 = df_compteurs["consommation_kwh"].quantile(0.25)
Q3 = df_compteurs["consommation_kwh"].quantile(0.75)
IQR = Q3 - Q1
```

---

## 🐛 Dépannage

| Problème | Solution |
|----------|----------|
| `ModuleNotFoundError: No module named 'pandas'` | Exécutez `pip install pandas numpy` |
| `FileNotFoundError: Data/brut/...` | Vérifiez que les fichiers CSV sont dans le bon dossier |
| `KeyError: 'colonne'` | Vérifiez que les CSV bruts ont les bonnes colonnes |
| Données nettoyées vides | Réduisez les filtres de validation dans `nettoyage.py` |

---

## 📈 Métriques & Résultats

Après exécution complète du pipeline :

- **Données brutes** : ~2 680 lignes
- **Après nettoyage** : ~2 500-2 600 lignes (doublons supprimés)
- **Couverture géographique** : 12-15 villes principales

---

## 📚 Ressources & Documentation

- **Pandas Documentation** : https://pandas.pydata.org/
- **SQL Documentation** : https://www.w3schools.com/sql/

---

## 👤 Auteur

Projet personnel - Data Analysis Pipeline

---

## 📄 Licence

MIT License - Libre d'utilisation pour usage personnel ou éducatif

---

## 💡 Améliorations Futures

- [ ] Validation automatisée des données avec des tests unitaires
- [ ] Création d'une base de données SQL complète
- [ ] Pipeline automatisé (cron/scheduler)
- [ ] Notifications en cas d'anomalie détectée
- [ ] Intégration API pour mises à jour automatiques
- [ ] Documentation Power BI détaillée

