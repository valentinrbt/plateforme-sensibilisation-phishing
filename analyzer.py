import re
import email
import urllib3
import requests
import time
import json
import os
import logging
from urllib.parse import urlparse
from email import policy
from email.parser import BytesParser
from bs4 import BeautifulSoup
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

historiqueDomaines = "historique_domaines.json"
doublesDomaines = ['co', 'edu', 'org', 'gov', 'ac', 'com']
domaineExclus = ['googleapis.com']  # Liste de domaines non considérés comme suspects

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def charger_historique_domaine():
    if os.path.exists(historiqueDomaines):
        with open(historiqueDomaines, "r") as fichier:
            return json.load(fichier)
    return {}

def enregister_domaine_analyse(data):
    with open(historiqueDomaines, "w") as fichier:
        json.dump(data, fichier, indent=4)

def load_double_extensions(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        double_extensions = set(line.strip() for line in file if line.strip())
    return double_extensions

# Liste des suffixes valides
DOUBLE_EXTENSIONS = load_double_extensions('public_suffix_list.dat')

def extraire_domaine(hostname):
    if hostname.startswith('www.'):
        hostname = hostname[4:]
    parts = hostname.split('.')
    
    if len(parts) < 2:
        return hostname # Pas assez d'éléments pour extraire
    
    last_two = '.'.join(parts[-2:])
    last_three = '.'.join(parts[-3:])
    
    if last_two in DOUBLE_EXTENSIONS and len(parts) >= 3:
        return last_three
    else:
        return last_two

# Extrait la date de création depuis une page WHOIS
def extraire_date_creation(soup):
    labels = ['Creation Date', 'created', 'registered']
    for label in labels:
        element_date = soup.find(string=lambda texte: texte and label in texte)
        if element_date:
            try:
                from dateutil.parser import parse
                parsed_date = parse(element_date, fuzzy=True)  # fuzzy=True => ignore les parties non date
                return parsed_date
            except ValueError as e:
                logger.error(f"Date parsing error: {e}")
    logger.warning("No creation date could be extracted from WHOIS page")
    return None

def verifier_domaine(domaine, historique_domaines, logs=None):
    if logs is None:
        logs = []
    if domaine in historique_domaines:
        return historique_domaines[domaine]

    # Ignore certains domaines légitimes connus
    for exception in domaineExclus:
        if domaine == exception:
            logs.append(f"Excluded domain: {domaine}")
            return True
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.6613.120 Safari/537.36',
    }

    params = {'search': domaine}
    time.sleep(0.2)
    response = requests.get('https://whois.gandi.net/en/results', params=params, headers=headers, verify=False)

    if response.status_code != 200:
        logs.append(f"Error {response.status_code} during domain verification: {domaine}")
        return False

    soup = BeautifulSoup(response.content, 'html.parser', from_encoding='utf-8')

    date_creation = extraire_date_creation(soup)
    if not date_creation:
        logs.append(f"Creation date not found for domain: {domaine}")
        is_valid = False
        historique_domaines[domaine] = is_valid
        enregister_domaine_analyse(historique_domaines)
        return is_valid

    # Calcul de l'âge du domaine
    date_actuelle = datetime.today()
    ecart_mois = (date_actuelle.year - date_creation.year) * 12 + date_actuelle.month - date_creation.month

    if ecart_mois < 6:
        logs.append(f"Domain {domaine} was created less than 6 months ago ({ecart_mois} months).")
        is_valid = False
    else:
        is_valid = True

    historique_domaines[domaine] = is_valid
    enregister_domaine_analyse(historique_domaines)
    return is_valid

# Extrait les liens cliquables depuis le contenu HTML
def extraire_lien_depuis_html(payload):
    payload = payload.decode('utf-8', errors='ignore') # Convertir l'objet bytes en str
    soup = BeautifulSoup(payload, 'html.parser')

    liens = soup.find_all('a', href=True)
    balise_style = soup.find_all('link', href=True)

    liens_style = set()

    # Parcourir toutes les balises <link> trouvées
    for lien in balise_style:
        href = lien['href']
        liens_style.add(href)
    liens_valides = []
    for lien in liens:
        href = lien['href']
        if href and not href.startswith('#') and href not in liens_style: # Eviter les liens vides
            liens_valides.append(href)
    return liens_valides

def extraire_domaines_depuis_lien(liste_liens):
    domaines = []
    for lien in liste_liens:
        try:
            parsed_url = urlparse(lien)
            logger.info(f"Parsed URL: {parsed_url}")
            domaine = extraire_domaine(parsed_url.netloc)
            logger.info(f"Extracted domain: {domaine}")
            domaines.append(domaine)
        except Exception as e:
            logger.error(f"Error extracting domain from link {lien}: {e}")
    return domaines

def parse_eml(chemin_fichier, historique_domaines, logs=None):
    if logs is None:
        logs = []

    with open(chemin_fichier, 'rb') as file:
        contenu_fichier = file.read()

    email = BytesParser(policy=policy.default).parsebytes(contenu_fichier)
    liste_domaines_resultats = []

    if email.is_multipart():
        for part in email.iter_parts():
            content_type = part.get_content_type()
            if content_type == 'text/html':
                payload = part.get_payload(decode=True)
                liste_liens = extraire_lien_depuis_html(payload)
                domaines = extraire_domaines_depuis_lien(liste_liens)

                for domaine in domaines:
                    time.sleep(0.1)
                    is_valid = verifier_domaine(domaine, historique_domaines, logs)
                    liste_domaines_resultats.append(is_valid)
                    if not is_valid:
                        logs.append(f"Domain {domaine} is suspicious")
                        return 'Suspect'
    else:
        logs.append("Email object is malformed or not multipart")

    if all(liste_domaines_resultats):
        logs.append("All domains from links are valid")
        return True
    else:
        logs.append("Unexpected condition reached in domain validation")
        return 'Suspect'

# Extrait et vérifie le domaine de l'expéditeur à partir de l'en-tête
def extraire_expediteur(chemin_fichier, historique_domaines, logs=None):
    if logs is None:
        logs = []

    with open(chemin_fichier, 'r') as fichier:
        contenu = fichier.read()
    
    try:
        msg = email.message_from_string(contenu)
    except Exception as e:
        logs.append(f"Failed to parse email content: {e}")
        logger.error(f"Email parsing failed: {e}")
        return 'Suspect' 
    for header, value in msg.items():
        if header.lower() == "received-spf":
            if 'pass' in value.lower(): # Vérifie si le SPF est passé
                from_header = msg.get("From")
                if from_header:
                    expression_from = re.compile(r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+)", re.IGNORECASE)
                    match = expression_from.search(from_header)

                    if match:
                        expediteur = match.group(1)
                        domaine = expediteur.split('@')[1]
                        domaine_expediteur = extraire_domaine(domaine)
                        logs.append(f"Sender domain: {domaine_expediteur}")
                        if verifier_domaine(domaine_expediteur, historique_domaines, logs):
                            logs.append("SPF is valid and domain is valid: " + domaine_expediteur)
                            logs.append("")
                            logs.append("[INFO] Link analysis")
                            return parse_eml(chemin_fichier, historique_domaines, logs)
                        else:
                            logs.append("SPF is valid but domain is suspicious: " + domaine_expediteur)
                            return 'Suspect'
                    else:
                        logs.append("SPF is valid but domain is suspicious: " + domaine_expediteur)
                        return 'Suspect'
                else:
                    logs.append("SPF header not found in the email")
                    return 'Suspect'

    logs.append("SPF validation failed")
    return 'Suspect'


def analyser_fichier_eml(chemin_fichier):
    logs = []
    penalty = 0 # Pénalité en cas de détection suspecte
    score = 100 # Score de confiance initial
    historique_domaines = charger_historique_domaine()

    logs.append("[INFO] Analyzing email headers")

    status = extraire_expediteur(chemin_fichier, historique_domaines, logs)

    if status == 'Suspect':
        #logs.append("Email is suspicious")
        penalty += 50

    elif status is True:
        penalty += 0
        #logs.append("Email is clean")
    else:
        penalty += 30
        #logs.append(f"Unexpected result status: {status}")

    # Vérifie tous les liens dans le corps du mail
    with open(chemin_fichier, 'rb') as f:
        contenu = f.read()
        msg = email.message_from_bytes(contenu)

        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == 'text/html':
                    payload = part.get_payload(decode=True)
                    if payload:
                        liens = list(set(extraire_lien_depuis_html(payload)))
                        logger.info(f"Extracted links: {liens}")
                        domaines = list(set(extraire_domaines_depuis_lien(liens)))
                        logger.info(f"Extracted domains: {domaines}")

                        for domaine in domaines:
                            logger.info(f"Checking domain: {domaine}")
                            if not verifier_domaine(domaine, historique_domaines, logs):
                                penalty += 5
                                logs.append(f"Suspicious link found, corresponding domain: {domaine}")
                        
                        if status == 'Suspect':
                            logs.append("The email is invalid")
                        elif status is True:
                            logs.append("The email is valid")
                        else:
                            logs.append(f"Unexpected status error: {status}")

    # Calcule le score final
    score = max(0, 100 - penalty)
    logs.insert(0, f"Trust score: {score}/100\n")

    # Retourne le statut + logs
    if status == 'Suspect':
        logger.info("\n".join(logs))
        return "Email is suspicious\n", '\n'.join(logs)
    elif status is True:
        logger.info("\n".join(logs))
        return "Email is clean\n", '\n'.join(logs)
    else:
        logger.info("\n".join(logs))
        return f"Error - Unexpected status: {status}\n", '\n'.join(logs)