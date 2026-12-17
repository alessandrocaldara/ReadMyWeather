# ReadMyWeather

A small REST API built on MeteoSwiss open data, with a Streamlit dashboard as its client. The API downloads the live readings of every Swiss automatic weather station, joins them with the station metadata and adds three operators on top: a comfort index, averages per canton and an advanced search.

<p>
  <img src="docs/rmw-geneva.jpg" alt="Dashboard with Geneva selected: temperature, humidity, rain, wind and advice" width="49%">
  <img src="docs/rmw-cantons.jpg" alt="Bar chart of the average temperature per Swiss canton" width="49%">
</p>

Case study: [alessandrocaldara.ch/projects/readmyweather.html](https://alessandrocaldara.ch/projects/readmyweather.html)

## The API

Flask, port 5000. Every answer is JSON.

| Method | Route | What it returns |
|---|---|---|
| `GET` | `/` | Status of the service and the list of routes |
| `GET` | `/raw` | The raw readings of every station, keyed by station code |
| `GET` | `/canton_stats` | **Aggregator**: average temperature per canton |
| `GET` | `/comfort` | **Transformer**: a comfort label for each station, from its temperature and humidity |
| `POST` | `/search` | **Filter**: the stations that match a JSON body `{"min_temp", "max_temp", "canton"}` (every field optional) |

Example:

```bash
curl -X POST http://127.0.0.1:5000/search \
     -H "Content-Type: application/json" \
     -d '{"min_temp": 0, "max_temp": 10, "canton": "GE"}'
```

Comfort labels: *Lourd* (muggy) above 25 °C with more than 60 % humidity, *Froid* (cold) below 10 °C, *Caniculaire* (heatwave) above 30 °C, *Agréable* (pleasant) otherwise.

## How it works

- **Live data**: `main_json.py` downloads the MeteoSwiss CSV of current readings ([`VQHA80.csv`](https://data.geo.admin.ch/ch.meteoschweiz.messwerte-aktuell/VQHA80.csv)): temperature, rain, wind, sunshine, humidity, radiation and pressure for each station. The result is cached in `data_capteurs.json` and downloaded again at most every 10 minutes.
- **Station metadata**: `main_xml.py` reads `info_capteurs.xml` (name, canton, data owner, altitude, first year of data) to give each reading a place.
- **Dashboard**: `streamlit_app.py` only talks to the API over HTTP. It has a local weather page with simple advice (clothing, umbrella, wind), the raw data, the canton averages as a chart, the comfort table with a filter and the advanced search form, which sends its criteria as a `POST` request.

<p>
  <img src="docs/rmw-comfort.jpg" alt="Table of stations with their comfort label" width="49%">
  <img src="docs/rmw-search.jpg" alt="Advanced search form with minimum and maximum temperature and canton code" width="49%">
</p>

The interface and the code comments are in French.

## Stack

Python · Flask · Streamlit · pandas · requests · MeteoSwiss open data (CSV + XML metadata)

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python ReadMyWeather_API.py          # terminal 1: the API on http://127.0.0.1:5000
streamlit run streamlit_app.py       # terminal 2: the dashboard
```

The first request downloads the current readings from MeteoSwiss, so the API needs an internet connection.

On a Mac, port 5000 is taken by AirPlay Receiver: turn it off in System Settings > General > AirDrop & Handoff before starting the API.

## Honest limits

- The wind alerts page of the dashboard calls a `/wind_alerts` route that the API does not define, so that page shows a server error.
- The local weather page reads the wind as `vent_kmh`, but the API returns it as `vent`, so the wind speed there shows 0.
- The comfort index uses fixed thresholds on temperature and humidity: it is a simple teaching operator, not a real heat index.

## Context

Group project for the course *Mashup, contextualisation et qualité des services* (TP3), University of Geneva, December 2025.
Built by Alessandro Caldara, Mattias Hansen and Nicolas Wilkinson.

Weather data: [MeteoSwiss open data](https://www.meteosuisse.admin.ch/services-et-publications/service/open-data.html).

## License

All rights reserved. This code is shared for viewing only: it may not be used, copied, modified or distributed without the authors' written permission. See [LICENSE](LICENSE).
