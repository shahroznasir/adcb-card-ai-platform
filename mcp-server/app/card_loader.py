import os
import json
import requests
from typing import List, Dict, Any

ADCB_CARDS_URL = "https://www.adcb.com/en/personal/cards/cards.json"
def get_local_fallback_path() -> str:
    """Helper to locate the local cards.json file relative to this script."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # data/ is a sibling of app/
    fallback_path = os.path.normpath(os.path.join(current_dir, "..", "data", "cards.json"))
    return fallback_path
def load_cards() -> List[Dict[str, Any]]:
    """
    Attempts to fetch ADCB cards from the direct website.
    If the website blocks the request (e.g. 403 Forbidden) or is offline,
    it falls back to reading the local JSON file.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        print(f"Attempting to fetch live cards from ADCB: {ADCB_CARDS_URL}")
        response = requests.get(ADCB_CARDS_URL, headers=headers, timeout=5)
        
        if response.status_code == 200:
            print("Successfully fetched live cards from ADCB!")
            return response.json()
        else:
            print(f"ADCB server returned status code: {response.status_code}. Falling back to local data.")
    except Exception as e:
        print(f"Error fetching live cards from ADCB: {str(e)}. Falling back to local data.")

    fallback_path = get_local_fallback_path()
    if os.path.exists(fallback_path):
        try:
            with open(fallback_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                print(f"Loaded fallback data from local storage: {fallback_path}")
                return data
        except Exception as e:
            print(f"Error reading local fallback file: {str(e)}")
    else:
        print(f"Warning: Fallback file not found at {fallback_path}")
        
    return []

if __name__ == "__main__":
    # Small test run
    cards = load_cards()
    print(f"Total cards loaded: {len(cards)}")
