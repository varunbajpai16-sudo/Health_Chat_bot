# app/services/external_api.py
import requests
import re
import pycountry  # pip install pycountry

WHO_ATHENA_BASE = "https://apps.who.int/gho/athena/api"
CDC_BASE = "https://data.cdc.gov/resource"

# WHO Disease → Indicator codes (expandable)
WHO_INDICATORS = {
    "tuberculosis": "TBINCIDENCE",
    "tb": "TBINCIDENCE",
    "malaria": "MALARIAINCIDENCE",
    "hiv": "HIV_0000000030",
    "diabetes": "DIABETESPREV",
    "influenza": "INFLUENZACASES",   # example code, check WHO API
    "flu": "INFLUENZACASES",
    "pneumonia": "PNEUMONIADEATHS",  # example code, check WHO API
}

# US states for CDC queries
US_STATES = {
    "alabama", "alaska", "arizona", "arkansas", "california", "colorado",
    "connecticut", "delaware", "florida", "georgia", "hawaii", "idaho",
    "illinois", "indiana", "iowa", "kansas", "kentucky", "louisiana",
    "maine", "maryland", "massachusetts", "michigan", "minnesota",
    "mississippi", "missouri", "montana", "nebraska", "nevada",
    "new hampshire", "new jersey", "new mexico", "new york", "north carolina",
    "north dakota", "ohio", "oklahoma", "oregon", "pennsylvania",
    "rhode island", "south carolina", "south dakota", "tennessee", "texas",
    "utah", "vermont", "virginia", "washington", "west virginia",
    "wisconsin", "wyoming"
}


def extract_country_and_year(query: str):
    """Extract country (ISO3) and year from query"""
    query = query.lower()
    year, country = None, None

    # Year
    match = re.search(r"\b(19[0-9]{2}|20[0-9]{2}|2100)\b", query)
    if match:
        year = match.group(1)

    # Country
    for c in pycountry.countries:
        if c.name.lower() in query:
            country = c.alpha_3
            break

    return country, year


def extract_state_and_year(query: str):
    """Extract U.S. state and year from query"""
    query = query.lower()
    year, state = None, None

    # Year
    match = re.search(r"\b(19[0-9]{2}|20[0-9]{2}|2100)\b", query)
    if match:
        year = match.group(1)

    # State
    for st in US_STATES:
        if st in query:
            state = st.title()
            break

    return state, year


def get_who_indicator(indicator_code: str, country: str = None, year: str = None):
    """Fetch WHO data"""
    try:
        url = f"{WHO_ATHENA_BASE}/GHO/{indicator_code}.json"
        params, filters = {}, []
        if country:
            filters.append(f"COUNTRY:{country.upper()}")
        if year:
            filters.append(f"YEAR:{year}")
        if filters:
            params["filter"] = ";".join(filters)

        res = requests.get(url, params=params, timeout=10)
        res.raise_for_status()
        data = res.json()
        facts = data.get("fact", [])
        if not facts:
            return None

        values = []
        for f in facts:
            val = f.get("Value")
            year_val, country_val = None, None
            for d in f.get("Dim", []):
                if d["category"] == "YEAR":
                    year_val = d["value"]
                if d["category"] == "COUNTRY":
                    country_val = d["value"]
            values.append({"year": year_val, "country": country_val, "value": val})
        return values
    except Exception as e:
        print("WHO API error:", e)
        return None


def get_cdc_disease_data(dataset_id: str, state: str = None, year: str = None, limit: int = 5):
    """Fetch CDC data"""
    try:
        url = f"{CDC_BASE}/{dataset_id}.json"
        params = {"$limit": limit}
        if state:
            params["state"] = state
        if year:
            params["year"] = year

        res = requests.get(url, params=params, timeout=10)
        res.raise_for_status()
        return res.json()
    except Exception as e:
        print("CDC API error:", e)
        return None
