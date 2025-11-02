from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import csv
from datetime import datetime
import time
import sys


def setup_driver(headless=True):
    chrome_options = Options()

    if headless:
        chrome_options.add_argument('--headless')

    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument(
        '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

    # Tenter d'utiliser webdriver-manager, sinon utiliser Chrome par défaut
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        print("✓ ChromeDriver installé via webdriver-manager")
    except ImportError:
        print("⚠ webdriver-manager non installé. Tentative avec ChromeDriver système...")
        try:
            driver = webdriver.Chrome(options=chrome_options)
            print("✓ ChromeDriver système utilisé")
        except Exception as e:
            print(f"❌ Erreur: {e}")
            print("\n Solutions:")
            print("1. Installez webdriver-manager: pip install webdriver-manager")
            print("2. Ou téléchargez ChromeDriver manuellement: https://chromedriver.chromium.org/")
            sys.exit(1)

    return driver


def scrape_barchart_futures(symbol, headless=True):
    """
    Scrape les données de futures depuis Barchart avec Selenium

    Args:
        symbol (str): Le symbole du contrat futures (ex: CCZ25)
        headless (bool): Mode headless ou non

    Returns:
        dict: Dictionnaire contenant les données extraites
    """

    url = f"https://www.barchart.com/futures/quotes/{symbol}/overview"
    driver = None

    try:
        print(f" Scraping des données pour {symbol}...")

        # Initialiser le driver
        driver = setup_driver(headless=headless)
        driver.get(url)

        # Attendre que la page charge (attendre un élément spécifique)
        wait = WebDriverWait(driver, 15)

        # Initialiser le dictionnaire de résultats
        data = {
            'symbol': symbol,
            'open': None,
            'close': None,
            'low': None,
            'high': None,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        # Attendre quelques secondes pour que Angular charge les données
        time.sleep(3)

        # Méthode 1: Chercher le Last Price (Close) avec l'attribut data-ng-class
        try:
            last_price_element = driver.find_element(By.CSS_SELECTOR, 'span.last-change[data-ng-class*="lastPrice"]')
            data['close'] = last_price_element.text.strip().replace(',', '')
            print(f"✓ Close trouvé: {data['close']}")
        except NoSuchElementException:
            print("⚠ Close non trouvé avec la méthode 1")

        # Méthode 2: Chercher Low Price avec data-ng-show
        try:
            low_elements = driver.find_elements(By.CSS_SELECTOR, 'div[data-ng-show*="lowPrice"]')
            for elem in low_elements:
                text = elem.text.strip().replace(',', '')
                if text and any(c.isdigit() for c in text):
                    data['low'] = text
                    print(f"✓ Low trouvé: {data['low']}")
                    break
        except NoSuchElementException:
            print("⚠ Low non trouvé avec la méthode 2")

        # Méthode 3: Chercher High Price avec data-ng-show
        try:
            high_elements = driver.find_elements(By.CSS_SELECTOR, 'div[data-ng-show*="highPrice"]')
            for elem in high_elements:
                text = elem.text.strip().replace(',', '')
                if text and any(c.isdigit() for c in text):
                    data['high'] = text
                    print(f"✓ High trouvé: {data['high']}")
                    break
        except NoSuchElementException:
            print("⚠ High non trouvé avec la méthode 3")

        # Méthode 4: Chercher Open dans les tableaux ou divs
        try:
            # Chercher tous les éléments de texte
            all_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Open') or contains(text(), 'open')]")

            for elem in all_elements:
                if elem.text.strip().lower() == 'open':
                    # Chercher la valeur dans le parent ou les éléments suivants
                    parent = elem.find_element(By.XPATH, './..')
                    value_elements = parent.find_elements(By.TAG_NAME, 'span')
                    value_elements.extend(parent.find_elements(By.TAG_NAME, 'div'))

                    for val_elem in value_elements:
                        text = val_elem.text.strip().replace(',', '')
                        if text and text != 'Open' and any(c.isdigit() for c in text):
                            data['open'] = text
                            print(f"✓ Open trouvé: {data['open']}")
                            break
                    if data['open']:
                        break
        except Exception as e:
            print(f"⚠ Erreur lors de la recherche Open: {e}")

        # Méthode alternative: Chercher dans un tableau de données
        try:
            rows = driver.find_elements(By.TAG_NAME, 'tr')
            for row in rows:
                cells = row.find_elements(By.TAG_NAME, 'td')
                if len(cells) >= 2:
                    label = cells[0].text.strip().lower()
                    value = cells[1].text.strip().replace(',', '')

                    if 'open' in label and data['open'] is None:
                        data['open'] = value
                        print(f"✓ Open trouvé (tableau): {data['open']}")
                    elif 'close' in label or 'last' in label and data['close'] is None:
                        data['close'] = value
                        print(f"✓ Close trouvé (tableau): {data['close']}")
                    elif 'low' in label and data['low'] is None:
                        data['low'] = value
                        print(f"✓ Low trouvé (tableau): {data['low']}")
                    elif 'high' in label and data['high'] is None:
                        data['high'] = value
                        print(f"✓ High trouvé (tableau): {data['high']}")
        except Exception as e:
            print(f"⚠ Erreur lors de la recherche dans les tableaux: {e}")

        # Afficher les résultats
        print("\n✅ Données extraites:")
        print(f"Symbol: {data['symbol']}")
        print(f"Open: {data['open'] or '❌ Non trouvé'}")
        print(f"Close/Last: {data['close'] or '❌ Non trouvé'}")
        print(f"Low: {data['low'] or '❌ Non trouvé'}")
        print(f"High: {data['high'] or '❌ Non trouvé'}")

        return data

    except TimeoutException:
        print(f"❌ Timeout: La page met trop de temps à charger")
        return None
    except Exception as e:
        print(f"❌ Erreur lors du scraping: {e}")
        return None
    finally:
        if driver:
            driver.quit()


def save_to_csv(data, filename='barchart_data.csv', mode='append'):
    """
    Sauvegarde les données dans un fichier CSV

    Args:
        data (dict): Dictionnaire contenant les données
        filename (str): Nom du fichier CSV
        mode (str): 'append' pour ajouter, 'overwrite' pour écraser
    """
    if data is None:
        print("❌ Aucune donnée à sauvegarder")
        return

    fieldnames = ['timestamp', 'symbol', 'open', 'close', 'low', 'high']

    try:
        import os
        file_exists = os.path.isfile(filename)

        file_mode = 'w' if mode == 'overwrite' else 'a'

        with open(filename, file_mode, newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            if not file_exists or mode == 'overwrite':
                writer.writeheader()

            writer.writerow(data)

        print(f"\n💾 Données sauvegardées dans '{filename}'")

    except Exception as e:
        print(f"❌ Erreur lors de la sauvegarde CSV: {e}")


if __name__ == "__main__":
    # Exemple d'utilisation
    symbol = "CCZ25"

    # headless=False pour voir le navigateur en action (utile pour le débogage)
    # headless=True pour exécuter en arrière-plan
    result = scrape_barchart_futures(symbol, headless=False)

    if result:
        # Sauvegarder en CSV
        save_to_csv(result, filename='barchart_data.csv', mode='append')

    # Exemple pour scraper plusieurs symboles
    # symbols = ["CCZ25", "GCZ25", "CLZ25"]
    # for sym in symbols:
    #     data = scrape_barchart_futures(sym, headless=True)
    #     if data:
    #         save_to_csv(data, mode='append')
    #     time.sleep(3)  # Pause entre chaque requête