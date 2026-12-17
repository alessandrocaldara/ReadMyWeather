from flask import Flask, jsonify, request
import main_json
import main_xml

app = Flask(__name__)

#=============================AGGREGATEURS====================================

#Aggrégateur 1 : indice confort: Si... "froid", "caniculaire", "lourd", "agréable".

def agg_1_comfort_data(data): #simple "heat index" en fonction de la température et l'humidité
    comfort_data = []
    for station in data:
        temp = station.get("temperature")
        hum = station.get("humidite")

        if temp == "-" or hum == "-":
            continue

        t = float(temp)
        h = float(hum)

        etat = "Agréable"
        if t > 25 and h > 60:   #Si T > 25 et Hum > 60% => "Lourd"
            etat = "Lourd"
        elif t < 10: #Si T < 5 => Froid
            etat = "Froid"
        elif t > 30:   #Si T > 30 => Caniculaire
            etat = "Caniculaire"
        else:
            etat = "Agreable" #Sinon => Agréable

        meta = main_xml.station_meta(station["station_abbr"])
        comfort_data.append({
            "station": station["station_abbr"],
            "nom": meta["name"] if meta else "Inconnu",
            "temperature": t,
            "humidite": h,
            "ressenti": etat #ajout du ressenti en output
        })
    return comfort_data

def data_raw():
    #Helper pour récupérer la liste propre des données.
    official_map = main_json.capteurs_map()
    return list(official_map.values())


def canton_temp_agg_2(data):
    #regroupe les stations par Canton et calcule la température moyenne par canton
    canton_temps = {}  # dictionnaire

    for station in data:
        temp = station.get("temperature")
        if temp == "-" or not isinstance(temp, (int, float)):
            continue

        abbr = station["station_abbr"]
        meta = main_xml.station_meta(abbr)

        canton = meta["canton"] if meta else None  #Récupération du canton via XML

        if canton:
            if canton not in canton_temps:
                canton_temps[canton] = []
            canton_temps[canton].append(float(temp))

    #calcul des moyennes
    results = {}
    for canton, values in canton_temps.items():
        avg = sum(values) / len(values)
        results[canton] = round(avg, 2)

    return results

def agg3_filter_advanced(data, criteria): #def filtre avancé (pour le search)
    results = []
    min_temp = criteria.get("min_temp")
    max_temp = criteria.get("max_temp")
    target_canton = criteria.get("canton")

    for station in data:
        meta = main_xml.station_meta(station["station_abbr"]) #verif canton
        canton = meta["canton"] if meta else None
        if target_canton:
            if not canton or canton.upper() != target_canton.upper():
                continue
        temp = station.get("temperature") #verif temp
        if temp == "-" or not isinstance(temp, (int, float)):
            continue

        t = float(temp)
        if min_temp is not None and t < float(min_temp):
            continue
        if max_temp is not None and t > float(max_temp):
            continue
        station_copy = station.copy()
        station_copy["nom"] = meta["name"] if meta else "Inconnu"
        station_copy["canton"] = canton
        results.append(station_copy)

    return results

#==========================API=================================

@app.route("/")
def home():
    return jsonify({
        "status": "online",
        "service": "ReadMyWeather API",
        "endpoints_get": [
            "/raw : Données brutes (MeteoSuisse)",
            "/canton_stats : (Agregateur) Température moyenne par canton",
            "/comfort : (Transformateur) Calcul du ressenti"
        ],
        "endpoints_post": [
            "/search : (Filtre Avance) JSON: {min_temp, max_temp, canton}"
        ]
    })

@app.route("/comfort")
def get_comfort():
    raw_map = main_json.capteurs_map() #on récupére les données
    raw_list = list(raw_map.values())

    result = agg_1_comfort_data(raw_list) #puis on rajoute le confort supplémentaire

    return jsonify({
        "description": "Analyse du confort thermique",
        "data": result
    })

@app.route("/raw")
def get_raw():
    official_map = main_json.capteurs_map()
    return jsonify(official_map)

@app.route("/canton_stats")
def get_canton_stats():
    data = data_raw()
    result = canton_temp_agg_2(data)

    return jsonify({
        "description": "Temperature moyenne par Canton",
        "data": result
    })
@app.route("/search", methods=["POST"])
def post_search():
    criteria = request.get_json()
    if not criteria:
        return jsonify({"error": "JSON requis pour la recherche"}), 400
    data = data_raw()
    results = agg3_filter_advanced(data, criteria)
    return jsonify({
        "count": len(results),
        "criteria": criteria,
        "results": results
    })
#=====================main=================================
if __name__ == "__main__":
    print("Lancement ou Refreshing...")
    app.run(debug=True, port=5000)

#fonctionnelle !! :)