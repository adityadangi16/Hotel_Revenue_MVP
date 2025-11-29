import requests
import pandas as pd
import config

def fetch_live_hotels_rapidapi(location_id, checkin_date, checkout_date):
    """
    Fetches live hotel data from Booking.com via RapidAPI.
    """
    # CORRECT URL for searching hotels
    url = f"https://{config.RAPID_API_HOST}/v1/hotels/search"

    querystring = {
        "checkin_date": checkin_date,
        "checkout_date": checkout_date,
        "units": "metric",
        "room_number": "1",
        "dest_id": location_id,
        "dest_type": "city",
        "adults_number": "1",
        "order_by": "popularity",
        "locale": "en-gb",
        "currency": "INR",
        "filter_by_currency": "INR" # Crucial parameter added
    }

    # These headers pull the Key and Host from your config.py file
    headers = {
        "x-rapidapi-key": config.RAPID_API_KEY,
        "x-rapidapi-host": config.RAPID_API_HOST
    }

    try:
        # Debug Print: Let's see what we are asking for
        print(f"Requesting RapidAPI: {url}")
        
        response = requests.get(url, headers=headers, params=querystring)
        data = response.json()
        
        hotels = []
        
        # Parsing logic for 'Booking.com' API
        if 'result' in data:
            for item in data['result']:
                try:
                    # Extract relevant data
                    hotel_name = item.get('hotel_name')
                    # Price is often nested. We use .get() to avoid crashes if missing.
                    price = item.get('min_total_price') 
                    rating = item.get('review_score')
                    latitude = item.get('latitude')
                    longitude = item.get('longitude')
                    
                    # Amenities are tricky in RapidAPI, so we use a placeholder for the MVP
                    amenities = "WIFI AC" 
                    
                    if hotel_name and price:
                         hotels.append({
                            "Hotel Name": hotel_name,
                            "Price": float(price),
                            "Rating": float(rating) if rating else 0.0,
                            "Amenities": amenities,
                            "Latitude": float(latitude),
                            "Longitude": float(longitude)
                        })
                except Exception:
                    continue
        
        if not hotels:
            # If hotels list is empty, print the raw data to debug why
            if 'result' not in data:
                 print("❌ RAPID API ERROR:", data)
            else:
                 print("⚠️ Warning: No hotels found in API response.")
            
        return pd.DataFrame(hotels)

    except Exception as e:
        print(f"RapidAPI Connection Error: {e}")
        return pd.DataFrame()