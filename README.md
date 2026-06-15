# Projet : PharmaAI - Prédiction de la Demande et Gestion Intelligente de Stock

#

Il vise à développer un système intelligent capable de :
- Prédire la demande future des médicaments
- Analyser les ventes historiques
- Optimiser la gestion des stocks
- Générer des recommandations automatiques de réapprovisionnement

---

# Objectif du projet

✔ Éviter les ruptures de stock  
✔ Réduire le surstock  
✔ Aider la prise de décision en pharmacie  
✔ Automatiser l’analyse des ventes  

---

#  Problématique

Les pharmacies rencontrent souvent :

- Ruptures de stock imprévues  
- Mauvaise estimation de la demande  
- Gestion manuelle des stocks  
- Absence de système prédictif  

Ce projet propose une solution basée sur le Machine Learning.

---

# Architecture du système

Base de données MySQL
↓
Extraction des données (export_data.py)
↓
Analyse exploratoire (EDA)
↓
Feature Engineering
↓
Entraînement du modèle (train.py)
↓
API FastAPI (main.py)
↓
Dashboard Streamlit (dashboard.py)

# Structure du projet
Medication-project/
│
├── main.py # API FastAPI (prédiction + recommandation)
├── train.py # Entrainement du modèle ML
├── export_data.py # Extraction des données depuis MySQL
├── dashboard.py # Interface utilisateur Streamlit
│
├── data/
│ └── ml_dataset.csv # Dataset généré depuis MySQL
│
├── model/
│ └── model.pkl # Modèle entraîné Random Forest
│
├── output/
│ └── restocking_recommendations.csv
│
├── venv/ # Environnement virtuel Python
└── README.md # Documentation du projet
└── requirements.txt# Bibliothèques utilisées


---

# Base de données MySQL

## Table : medications
- id
- name
- category
- purchase_price
- sale_price
- min_stock_level

---

## Table : sales
- id
- medication_id
- quantity_sold
- sale_date
- total_price

---

## Table : purchases
- id
- medication_id
- quantity_purchased
- purchase_date
- total_cost
- lead_time_days

---

## Table : stock_movements
- id
- medication_id
- current_stock
- last_updated

---

# Etapes du projet

## 1 Extraction des données
Script :
export_data.py
Role :
- Connexion MySQL
- Extraction des ventes
- Création du dataset ML
Résultat :
data/ml_dataset.csv

---

## 2 Analyse des données (EDA)

Analyse :
- Distribution des ventes
- Médicaments les plus vendus
- Tendances temporelles
- Analyse des stocks

---

## 3 Feature Engineering

Création des variables :
- rolling_7 → moyenne des 7 derniers jours
- rolling_30 → moyenne des 30 derniers jours
- day_of_week → jour de la semaine
- month → mois

---

## 4 Modèle Machine Learning

Algorithme utilisé :

RandomForestRegressor

- Robuste
- Bonne précision
- Gère les données non linéaires
- Réduit le surapprentissage

---
## 5 Évaluation du modèle

Métriques utilisées :
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)

 servent uniquement à mesurer la performance du modèle.

---
## 6 API FastAPI

Fichier :

main.py

Endpoints :

### GET /
- Vérifie que l’API fonctionne

### POST /predict
- Prédit la demande future

### POST /recommend
- Génère une recommandation de stock

---
## 7 Dashboard Streamlit

Fichier :

dashboard.py

Fonctions :
- Sélection des médicaments
- Affichage des prédictions
- Indicateurs de stock
- Graphiques interactifs
- Recommandations automatiques

---

# Flux du système


Utilisateur → Dashboard
↓
API FastAPI
↓
MySQL Database
↓
Modèle ML (Random Forest)
↓
Résultat (prédiction + recommandation)
---

# Exemple de résultat API

## Predict

{
  "medication_id": 1,
  "rolling_7": 2,
  "rolling_30": 1.73,
  "predicted_demand": 0.2
}

Recommend
{
  "medication_id": 1,
  "medication_name": "Paracétamol 500mg",
  "predicted_demand": 0.2,
  "current_stock": 114,
  "min_stock_level": 30,
  "estimated_remaining_stock": 113.8,
  "priority_level": "BASSE",
  "recommendation_status": "OK"
}