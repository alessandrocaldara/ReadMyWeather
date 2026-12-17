import os
import xml.etree.ElementTree as ET


dir_path = os.path.dirname(os.path.realpath(__file__))

file_name1 = "utilisateurs.xml"
file_name2 = "info_capteurs.xml"

xml_utilisateurs = dir_path + "/" + file_name1  #utilisateurs
xml_info_capteurs = dir_path + "/" + file_name2  #info_capteurs


def get_xml_root(file_path):
        tree = ET.parse(file_path)
        return tree.getroot()


def write_xml(file_path, root):
    tree = ET.ElementTree(root)
    tree.write(file_path, encoding="utf-8", xml_declaration=True)


def read_user():
    root = get_xml_root(xml_utilisateurs)
    utilisateurs = root.find("utilisateur")

    fav = utilisateurs.findtext("localite_fav")             #Localité favorite
    if fav is None:
        fav = ""
    fav = fav.strip()

    autres_raw = utilisateurs.findtext("autre_localite")    #Autres localités
    if autres_raw is None:
        autres_raw = ""
    autres_raw = autres_raw.strip()

    autres = []
    morceaux = autres_raw.split("|")
    for m in morceaux:
        m = m.strip()
        if m != "":
            autres.append(m)

    deg_choisi = utilisateurs.findtext("deg_choisi")      #Degrés choisis (C ou F)
    if deg_choisi == "1":
        deg = "F"
    else:
        deg = "C"

    ordre_texte = utilisateurs.findtext("ordre_affichage") #Ordre d’affichage
    if ordre_texte is None or ordre_texte == "":
        ordre_texte = "0,1,2,3,4,5,6,7"

    ordre_idx = []
    elements = ordre_texte.split(",")
    for e in elements:
        e = e.strip()
        if e.isdigit():
            ordre_idx.append(int(e))

    if len(ordre_idx) == 0:
        ordre_idx = [0,1,2,3,4,5,6,7]

    return {
        "fav": fav,
        "autres": autres,
        "deg": deg,
        "ordre_idx": ordre_idx,
        "root": root,
        "node": utilisateurs
    }

def write_user(fav=None, autres=None, deg=None, ordre_idx=None):
    root = get_xml_root(xml_utilisateurs)
    u = root.find("utilisateur")

    if fav is not None:
        u.find("localite_fav").text = fav

    if autres is not None:
        texte_autres = ""
        for i in range(len(autres)):
            texte_autres = texte_autres + autres[i]
            if i < len(autres) - 1:
                texte_autres = texte_autres + "|"
        u.find("autre_localite").text = texte_autres

    if deg is not None:
        if deg == "F":
            u.find("deg_choisi").text = "1"
        else:
            u.find("deg_choisi").text = "0"

    if ordre_idx is not None:
        texte_ordre = ""
        for i in range(len(ordre_idx)):
            texte_ordre = texte_ordre + str(ordre_idx[i])
            if i < len(ordre_idx) - 1:
                texte_ordre = texte_ordre + ","
        u.find("ordre_affichage").text = texte_ordre

    write_xml(xml_utilisateurs, root)

def station_meta(abbr):
    root = get_xml_root(xml_info_capteurs)
    for c in root.findall("capteur"):
        if c.findtext("station_abbr") == abbr:
            return {
                "abbr": abbr,
                "name": c.findtext("station_name"),
                "canton": c.findtext("station_canton"),
                "owner": c.findtext("station_dataowner"),
                "since": c.findtext("station_data_since"),
                "height": float(c.findtext("station_height_masl")),
            }
    return None


"""
Références : 
- TP2: Utiliser une API existante de Akouété Antonin Sedoh & Giovanna Di Marzo Serugendo (cours : Mashup, contextualisation et qualité des services 2025)
- Liens API et documentation : https://opendatadocs.meteoswiss.ch/fr/a-data-groundbased/a1-automatic-weather-stations?Structure+des+donn%C3%A9es=un-fichier-contenant-toutes-les-stations
- https://www.meteosuisse.admin.ch/services-et-publications/service/open-data.html
- L'application a été programmé avec l'aide d'intelligence artificielle tel que Gemini ainsi que ChatGPT
"""