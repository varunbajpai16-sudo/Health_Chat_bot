import json
import os
from flask import current_app

def load_data():
    """Load disease data with better error handling"""
    try:
        possible_paths = [
            os.path.join(current_app.root_path, "data", "diseases.json"),
            os.path.join(current_app.root_path, "..", "data", "diseases.json"),
            os.path.join(os.path.dirname(__file__), "..", "data", "diseases.json"),
            os.path.join(current_app.root_path, "diseases.json")
        ]
        
        for data_path in possible_paths:
            if os.path.exists(data_path):
                with open(data_path, "r", encoding="utf-8-sig") as f:
                    data = json.load(f)
                    print(f"DEBUG - Successfully loaded {len(data)} diseases from: {data_path}")
                    print(f"DEBUG - Available diseases: {list(data.keys())}")
                    return data
        
        print("DEBUG - Could not find diseases.json in any location")
        return {}
        
    except json.JSONDecodeError as e:
        print(f"DEBUG - JSON decode error: {e}")
        return {}
    except Exception as e:
        print(f"DEBUG - Error loading diseases: {e}")
        return {}

def find_disease_by_name(name: str):
    if not name:
        print("DEBUG - Empty disease name provided")
        return None
        
    db = load_data()
    if not db:
        print("DEBUG - No disease database loaded")
        return None
    
    search_name = name.lower().strip()
    print(f"DEBUG - Searching for disease: '{search_name}'")
    
    # Clean the search name - remove common prefixes
    clean_name = search_name
    prefixes = ['what is', 'symptoms of', 'treatment for', 'prevention of', 'how to']
    for prefix in prefixes:
        if prefix in clean_name:
            clean_name = clean_name.replace(prefix, '').strip()
    
    # 1. Exact key match (most important)
    if clean_name in db:
        print(f"DEBUG - Exact key match: {clean_name}")
        return db[clean_name]
    
    # 2. Check all keys for partial matches
    for key in db.keys():
        key_lower = key.lower()
        
        # Exact match after cleaning
        if clean_name == key_lower:
            print(f"DEBUG - Cleaned name match: {key}")
            return db[key]
        
        # Partial match
        if clean_name in key_lower or key_lower in clean_name:
            print(f"DEBUG - Partial key match: {key}")
            return db[key]
    
    # 3. Check disease names in values
    for key, disease_data in db.items():
        disease_name = disease_data.get('name', '').lower()
        if not disease_name:
            continue
            
        if clean_name in disease_name or disease_name in clean_name:
            print(f"DEBUG - Disease name match: {disease_name}")
            return disease_data
        
        # Check word by word
        clean_words = set(clean_name.split())
        disease_words = set(disease_name.split())
        common_words = clean_words.intersection(disease_words)
        
        if common_words and any(len(word) > 3 for word in common_words):
            print(f"DEBUG - Word-based match: {disease_name}")
            return disease_data
    
    print(f"DEBUG - No match found for: '{search_name}' (cleaned: '{clean_name}')")
    print(f"DEBUG - Available keys: {list(db.keys())}")
    return None
