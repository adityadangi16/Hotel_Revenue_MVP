import requests
import config
import json

def find_correct_id():
    print("🔍 Searching for 'Bengaluru' ID...")
    
    url = f"https://{config.RAPID_API_HOST}/v1/hotels/locations"
    
    querystring = {
        "name": "Bengaluru",
        "locale": "en-gb"
    }

    headers = {
        "x-rapidapi-key": config.RAPID_API_KEY,
        "x-rapidapi-host": config.RAPID_API_HOST
    }

    try:
        response = requests.get(url, headers=headers, params=querystring)
        data = response.json()
        
        # Print the raw data so we can see the options
        print("\n--- API RESPONSE (Locations) ---")
        # print(json.dumps(data, indent=2)) 
        
        # Look for the correct city ID
        found_id = None
        
        # Different APIs structure this differently, checking common patterns
        results = data if isinstance(data, list) else data.get('result', [])
        
        for item in results:
            name = item.get('name', '')
            dest_type = item.get('dest_type', '')
            dest_id = item.get('dest_id', '')
            country = item.get('country', '')
            
            print(f"Found: {name} ({dest_type}) - ID: {dest_id} - Country: {country}")
            
            if name == "Bengaluru" and dest_type == "city":
                found_id = dest_id
                print(f"\n✅ MATCH FOUND! The correct ID for Bengaluru is: {found_id}")
                break
        
        if found_id:
            return found_id
        else:
            print("❌ Could not auto-detect ID. Check the list above.")
            return None

    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    new_id = find_correct_id()
    if new_id:
        print(f"\n👉 ACTION: Go to config.py and change BENGALURU_DEST_ID to: \"{new_id}\"")