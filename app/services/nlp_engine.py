from fuzzywuzzy import process
import json
import os
from flask import current_app
import re

def load_disease_data():
    """Load all disease names from JSON with better handling"""
    try:
        # Try to get data from disease_lookup to ensure consistency
        from .disease_lookup import load_data as load_disease_json
        json_data = load_disease_json()
        
        if not json_data:
            print("DEBUG - No JSON data found, using fallback")
            return get_fallback_diseases()
        
        # Extract all possible names: keys, full names, and variations
        disease_names = []
        
        for key, disease_info in json_data.items():
            # Add the key itself
            disease_names.append(key)
            
            # Add the full disease name
            if 'name' in disease_info:
                disease_names.append(disease_info['name'])
            
            # Add common variations and abbreviations
            variations = get_disease_variations(key)
            disease_names.extend(variations)
        
        # Remove duplicates and empty values
        disease_names = list(set([name for name in disease_names if name and len(name) > 2]))
        
        print(f"DEBUG - Loaded {len(disease_names)} disease names for matching")
        return disease_names
        
    except Exception as e:
        print(f"DEBUG - Error loading disease data: {e}")
        return get_fallback_diseases()

def get_fallback_diseases():
    """Fallback disease list with common variations"""
    return [
        "flu", "influenza", "cold", "common cold", "covid", "covid19", "coronavirus",
        "diabetes", "malaria", "asthma", "hypertension", "high blood pressure", "bp",
        "tuberculosis", "tb", "hepatitis", "hep", "typhoid", "typhoid fever",
        "headache", "fever", "cough", "chickenpox", "dengue", "pneumonia"
    ]

def get_disease_variations(disease_key):
    """Get common variations for each disease"""
    variations_map = {
        'flu': ['influenza', 'flu virus', 'seasonal flu'],
        'cold': ['common cold', 'cold virus', 'rhinovirus'],
        'covid': ['covid19', 'coronavirus', 'sars-cov-2'],
        'diabetes': ['sugar diabetes', 'high blood sugar', 'diabetes mellitus'],
        'malaria': ['malaria parasite', 'mosquito disease'],
        'asthma': ['asthmatic', 'breathing problem', 'wheezing'],
        'hypertension': ['high blood pressure', 'high bp', 'htn'],
        'tuberculosis': ['tb', 'tuber', 'consumption'],
        'hepatitis': ['hep', 'liver inflammation', 'viral hepatitis'],
        'typhoid': ['typhoid fever', 'enteric fever', 'salmonella typhi'],
        'chickenpox': ['varicella', 'chicken pox'],
        'dengue': ['breakbone fever', 'dengue fever'],
        'pneumonia': ['lung infection', 'chest infection']
    }
    return variations_map.get(disease_key, [])

# Pre-load disease names
KNOWN_DISEASES = load_disease_data()

def simple_intent(text: str):
    if not text or not text.strip():
        return {'type': 'unknown', 'value': None}

    query = text.lower().strip()
    print(f"DEBUG - Processing query: '{query}'")
    
    # Check if this is definitely a health-related query
    health_keywords = [
        'symptom', 'treatment', 'prevent', 'cure', 'medicine', 'drug',
        'have', 'got', 'suffering', 'pain', 'fever', 'cough', 'headache',
        'disease', 'illness', 'sick', 'condition', 'what is', 'how to',
        'cause', 'reason', 'diagnose', 'test', 'vaccine', 'shot'
    ]
    
    is_health_query = any(keyword in query for keyword in health_keywords)
    
    # If it's clearly a health query but short, be more lenient
    is_short_health_query = (is_health_query and len(query.split()) <= 4)
    
    # 1. First, try direct matching for common diseases
    direct_matches = {
        'diabetes': 'diabetes',
        'malaria': 'malaria', 
        'asthma': 'asthma',
        'hypertension': 'hypertension',
        'tuberculosis': 'tuberculosis',
        'typhoid': 'typhoid',
        'tb': 'tuberculosis',
        'bp': 'hypertension',
        'hep': 'hepatitis',
        'dengue': 'dengue',
        'pneumonia': 'pneumonia'
    }
    
    for word in query.split():
        if word in direct_matches:
            print(f"DEBUG - Direct word match: {word} -> {direct_matches[word]}")
            return {'type': 'disease_lookup', 'value': direct_matches[word]}
    
    # 2. Try fuzzy matching with lower threshold for health queries
    result = process.extractOne(query, KNOWN_DISEASES)
    if result:
        match, score = result
        print(f"DEBUG - Fuzzy match: '{match}' with score {score}")
        
        # Lower threshold for health-related queries
        threshold = 50 if (is_health_query or is_short_health_query) else 65
        
        if score > threshold:
            # Map variations back to main disease keys
            mapped_disease = map_variation_to_key(match)
            print(f"DEBUG - Mapped to: '{mapped_disease}'")
            return {'type': 'disease_lookup', 'value': mapped_disease}
    
    # 3. If fuzzy matching failed but it's a health query, try harder
    if is_health_query:
        for disease in KNOWN_DISEASES:
            disease_lower = disease.lower()
            # Check if any disease name is in the query
            if disease_lower in query and len(disease) > 3:
                mapped_disease = map_variation_to_key(disease)
                print(f"DEBUG - Fallback match: '{disease}' -> '{mapped_disease}'")
                return {'type': 'disease_lookup', 'value': mapped_disease}
    
    print("DEBUG - No disease match found")
    return {'type': 'unknown', 'value': None}

def map_variation_to_key(variation: str):
    """Map disease variations back to their main JSON keys"""
    mapping = {
        'influenza': 'flu',
        'common cold': 'cold',
        'covid19': 'covid',
        'coronavirus': 'covid',
        'high blood pressure': 'hypertension',
        'tuberculosis (tb)': 'tuberculosis',
        'tb': 'tuberculosis',
        'typhoid fever': 'typhoid',
        'chickenpox': 'chickenpox',
        'varicella': 'chickenpox',
        'dengue fever': 'dengue',
        'breakbone fever': 'dengue',
        'lung infection': 'pneumonia'
    }
    
    variation_lower = variation.lower()
    
    # Check exact mappings first
    if variation_lower in mapping:
        return mapping[variation_lower]
    
    # Check partial mappings
    for key, value in mapping.items():
        if key in variation_lower:
            return value
    
    # Return the original if no mapping found
    return variation_lower