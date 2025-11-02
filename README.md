# Barchart Futures Data Scraper

Un outil Python pour extraire automatiquement les données de contrats futures depuis Barchart.com. Ce projet m'a été utile pour récupérer les prix OHLC (Open, High, Low, Close) de différents contrats futures sans avoir à payer pour une API premium.

## 🎯 Pourquoi ce projet ?

En travaillant sur des analyses de marchés financiers, j'avais besoin de récupérer régulièrement les données de contrats futures (café, or, pétrole, etc.) depuis Barchart. Plutôt que de copier-coller manuellement ou de payer pour un abonnement API, j'ai développé ce scraper qui fait le job automatiquement.

## 📋 Fonctionnalités

- **Extraction automatique** des données OHLC pour n'importe quel symbole de futures
- **Export en CSV** pour une analyse facile dans Excel, Python ou R
- **Mode headless** pour tourner en arrière-plan sans ouvrir de fenêtre de navigateur
- **Gestion intelligente** du ChromeDriver (installation automatique si besoin)
- **Multi-symboles** : scraper plusieurs contrats en une seule exécution
- **Horodatage** : chaque extraction est datée pour le suivi historique

## 🛠️ Installation

### Prérequis

Vous aurez besoin de Python 3.7 ou supérieur. Pour vérifier votre version :

```bash
python --version
```

### Dépendances

Installez les bibliothèques nécessaires :

```bash
pip install selenium webdriver-manager
```

**Note :** Le script gère automatiquement l'installation de ChromeDriver grâce à `webdriver-manager`. Plus besoin de télécharger manuellement ChromeDriver et de gérer les chemins !

## 🚀 Utilisation rapide

### Exemple basique

```python
from barchart_scraper import scrape_barchart_futures, save_to_csv

# Scraper un contrat spécifique (ex: Cocoa December 2025)
symbol = "CCZ25"
data = scrape_barchart_futures(symbol, headless=False)

if data:
    save_to_csv(data, filename='barchart_data.csv', mode='append')
```

### Scraper plusieurs contrats

```python
symbols = ["CCZ25", "GCZ25", "CLZ25"]  # Cocoa, Gold, Crude Oil

for sym in symbols:
    data = scrape_barchart_futures(sym, headless=True)
    if data:
        save_to_csv(data, mode='append')
    time.sleep(3)  # Petit délai entre chaque requête
```

### Lancer le script directement

Le fichier `barchart_scraper.py` peut être exécuté tel quel :

```bash
python scripts-etl/barchart_scraper.py
```

Par défaut, il va scraper le contrat CCZ25 (Cocoa) et sauvegarder les résultats dans `barchart_data.csv`.

## 📊 Format des données

Le CSV généré contient les colonnes suivantes :

| Colonne    | Description                           | Exemple             |
|------------|---------------------------------------|---------------------|
| timestamp  | Date et heure de l'extraction         | 2025-11-02 14:30:15 |
| symbol     | Symbole du contrat futures            | CCZ25               |
| open       | Prix d'ouverture                      | 8450.00             |
| close      | Prix de clôture (ou dernier prix)     | 8475.00             |
| low        | Prix le plus bas de la session        | 8435.00             |
| high       | Prix le plus haut de la session       | 8490.00             |

## 🔧 Configuration avancée

### Mode d'affichage

```python
# Voir le navigateur en action (utile pour le débogage)
data = scrape_barchart_futures(symbol, headless=False)

# Mode silencieux (recommandé pour la production)
data = scrape_barchart_futures(symbol, headless=True)
```

### Gestion du CSV

```python
# Ajouter aux données existantes
save_to_csv(data, filename='mes_donnees.csv', mode='append')

# Écraser le fichier existant
save_to_csv(data, filename='mes_donnees.csv', mode='overwrite')
```

## 🧩 Architecture du code

Le script est organisé en trois fonctions principales :

### 1. `setup_driver(headless=True)`

Configure et initialise le navigateur Chrome avec Selenium. Cette fonction :
- Gère l'installation automatique de ChromeDriver via webdriver-manager
- Configure les options Chrome pour éviter la détection du bot
- Retourne un driver prêt à l'emploi

### 2. `scrape_barchart_futures(symbol, headless=True)`

C'est le cœur du scraper. Elle :
- Navigue vers la page Barchart du symbole demandé
- Attend que la page charge complètement (gestion Angular)
- Utilise plusieurs stratégies pour localiser les données (CSS, XPath, tableaux)
- Extrait les valeurs OHLC de manière robuste
- Retourne un dictionnaire avec toutes les données

**Stratégies d'extraction :** J'ai implémenté 4 méthodes différentes car Barchart utilise Angular et les sélecteurs peuvent varier. Si une méthode échoue, une autre prend le relais.

### 3. `save_to_csv(data, filename, mode)`

Sauvegarde proprement les données dans un fichier CSV :
- Crée le fichier avec les en-têtes si nécessaire
- Ajoute les nouvelles données sans écraser l'existant (mode append)
- Gère l'encodage UTF-8 pour éviter les problèmes de caractères

## 💡 Astuces et bonnes pratiques

### Délai entre les requêtes

Si vous scrapez plusieurs symboles, ajoutez toujours un délai :

```python
import time
time.sleep(3)  # 3 secondes entre chaque scrape
```

Cela évite de surcharger le serveur et de se faire bloquer.

### Symboles de contrats futures

Les symboles suivent généralement ce format : `[CODE][MOIS][ANNÉE]`

Exemples :
- `CCZ25` : Cocoa, décembre 2025
- `GCZ25` : Gold, décembre 2025
- `CLH26` : Crude Oil, mars 2026

Codes des mois :
- F = Janvier, G = Février, H = Mars, J = Avril, K = Mai, M = Juin
- N = Juillet, Q = Août, U = Septembre, V = Octobre, X = Novembre, Z = Décembre

### Gestion des erreurs

Le script est robuste et affiche des messages clairs :
- ✓ : Donnée trouvée avec succès
- ⚠ : Avertissement (donnée non trouvée mais non bloquant)
- ❌ : Erreur critique

Si certaines données ne sont pas trouvées, vérifiez d'abord que le symbole existe sur Barchart.

## 🐛 Dépannage

### ChromeDriver introuvable

Si vous voyez cette erreur, installez `webdriver-manager` :

```bash
pip install webdriver-manager
```

### Timeout ou page qui ne charge pas

Augmentez le délai d'attente dans le code (ligne 79) :

```python
wait = WebDriverWait(driver, 20)  # 20 secondes au lieu de 15
```

### Données non trouvées

Barchart change parfois son interface. Lancez d'abord en mode `headless=False` pour voir ce qui se passe dans le navigateur.

## 📝 Versions

Le projet contient deux versions du scraper :

- **barchart_scraper4.py** : Version précédente (plus simple)
- **barchart_scraper5.py** : Version actuelle (plus robuste, recommandée)

La version 5 inclut plusieurs améliorations :
- Meilleure gestion des erreurs
- Stratégies multiples d'extraction
- Messages de log plus clairs
- Fallback si webdriver-manager n'est pas installé

## ⚖️ Considérations légales

Ce script est destiné à un usage personnel et éducatif. Vérifiez toujours les conditions d'utilisation du site web que vous scrapez. Barchart propose des API payantes pour un usage commercial intensif.

Quelques règles à respecter :
- Ne pas surcharger les serveurs (utilisez des délais)
- Ne pas revendre les données obtenues
- Respecter le fichier robots.txt du site


## 📧 Contact

Pour toute question ou suggestion, ouvrez une issue sur ce repo.

---

**Disclaimer :** Ce projet a été créé dans un but éducatif. L'auteur n'est pas responsable de l'utilisation qui en est faite. Utilisez-le de manière responsable et éthique.

