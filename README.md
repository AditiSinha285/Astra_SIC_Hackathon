# ASTRA — LIVE NASA NEO Tracker

This version uses the **actual NASA NeoWs API** instead of demo data.

NASA's official NeoWs endpoint:
https://api.nasa.gov/neo/rest/v1/feed

The application requests a date range, converts NASA's JSON response into a
Pandas DataFrame, and then uses that DataFrame for the dashboard, filters,
tables, and charts.

## Run

Open this folder in VS Code.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## NASA API key

The app starts with `DEMO_KEY`, which is useful for testing.

For a project/hackathon, create your own NASA API key from NASA's API portal:
https://api.nasa.gov/

Then paste it into the "NASA API key" field in the Streamlit sidebar.

Do NOT put your private API key directly into app.py or commit it to GitHub.

## How the data flows

NASA NeoWs
    ↓
requests.get()
    ↓
JSON
    ↓
Pandas DataFrame
    ↓
cleaning / filtering / analysis
    ↓
Plotly charts + Streamlit tables + Folium map

## Important

NeoWs provides asteroid close-approach data, estimated diameter,
relative velocity, potentially hazardous classification, and NASA/JPL IDs.

The Folium satellite map is an Earth observation layer. Asteroids in the
NeoWs feed do not have ordinary Earth latitude/longitude coordinates, so they
should not be plotted as if they were locations on Earth's surface.

NASA API documentation:
https://api.nasa.gov/

JPL/CNEOS API documentation:
https://ssd-api.jpl.nasa.gov/doc/cad.html
