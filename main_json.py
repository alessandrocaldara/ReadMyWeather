import json
import os
import time
import csv
import urllib.request
from datetime import datetime


URL_CSV = "https://data.geo.admin.ch/ch.meteoschweiz.messwerte-aktuell/VQHA80.csv"
dir_path = os.path.dirname(os.path.realpath(__file__))

file_name1 = "info_commune.json"
file_name2 = "data_capteurs.json"

json_info_commune = os.path.join(dir_path, file_name1)
json_data_capteurs = os.path.join(dir_path, file_name2)


def read_json(file_path):
    if not os.path.exists(file_path):
        return {}
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def format_meteo_date(date_str):
    try:
        dt = datetime.strptime(date_str, "%Y%m%d%H%M") #YYYYMMDDHHmm
        return dt.strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return date_str


def update_weather_data():
    needs_update = True

    print("Vérification si de nouvelles données sont disponible...")
    if os.path.exists(json_data_capteurs):
        last_modified = os.path.getmtime(json_data_capteurs)
        if time.time() - last_modified < 600:  #10 minutes
            needs_update = False

    if not needs_update:
        return

    print("Téléchargement des nouvelles données MétéoSuisse en cours...")

    try:
        response = urllib.request.urlopen(URL_CSV)
        content = response.read().decode('utf-8').splitlines()

        reader = csv.DictReader(content, delimiter=';')

        new_data_list = []
        last_date = ""

        for row in reader:
            abbr = row.get('Station/Location', '')
            if not abbr: continue
            raw_date = row.get('Date', '')
            if raw_date > last_date:
                last_date = raw_date

            def get_val(key, default='-'):
                val = row.get(key, '-')
                return float(val) if val != '-' else '-'

            entry = {
                "station_abbr": abbr,
                "temperature": get_val('tre200s0'),
                "precipitations": get_val('rre150z0'),
                "vent": get_val('fu3010z0'),
                "ensoleillement": get_val('sre000z0'),
                "humidite": get_val('ure200s0'),
                "rayonnement": get_val('gre000z0'),
                "pression": get_val('pp0qffs0')
            }
            new_data_list.append(entry)

        formatted_date = format_meteo_date(last_date)
        final_json = {
            "last_update": formatted_date,
            "data_capteurs": new_data_list
        }

        write_json(json_data_capteurs, final_json)
        print("Données mises à jour avec succès.")

    except Exception as e:
        print(f"Erreur lors de la mise à jour des données : {e}")


def get_data_timestamp():
    data = read_json(json_data_capteurs)
    return data.get("last_update", "Date inconnue")


def capteurs_map():
    update_weather_data()

    data = read_json(json_data_capteurs)
    if not data or "data_capteurs" not in data:
        return {}

    data_list = data["data_capteurs"]

    capteurs_dict = {}
    for d in data_list:
        abbr = d["station_abbr"]
        capteurs_dict[abbr] = d
    return capteurs_dict


def info_commune_by_abbr():
    data = read_json(json_info_commune)
    if not data or "info_commune" not in data:
        return {}

    info_commune = data["info_commune"]
    communes_dict = {}
    for d in info_commune:
        abbr = d["station_abbr"]
        communes_dict[abbr] = d
    return communes_dict


def find_abbr_by_npa(npa):
    data = read_json(json_info_commune)
    if not data or "info_commune" not in data:
        return None

    info_commune = data["info_commune"]

    for d in info_commune:
        npa_donne = str(d.get("NPA", "")).strip()
        if npa_donne == str(npa).strip():
            return d["station_abbr"]

    return None

"""
Références : 
- TP2: Utiliser une API existante de Akouété Antonin Sedoh & Giovanna Di Marzo Serugendo (cours : Mashup, contextualisation et qualité des services 2025)
- Liens API et documentation : https://opendatadocs.meteoswiss.ch/fr/a-data-groundbased/a1-automatic-weather-stations?Structure+des+donn%C3%A9es=un-fichier-contenant-toutes-les-stations
- https://www.meteosuisse.admin.ch/services-et-publications/service/open-data.html
"""