import requests
import pandas as pd
import config

def fetch_live_hotels_rapidapi(location_id, checkin_date, checkout_date):
    """
    Fetches live hotel data from Booking.com via RapidAPI.
    """
    # Endpoint for searching hotels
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
        "currency": "INR"
    }

    headers = {
        "x-rapidapi-key": config.RAPID_API_KEY,
        "x-rapidapi-host": config.RAPID_API_HOST
    }

    try:
        print(f"🔌 Connecting to RapidAPI... (Dates: {checkin_date} to {checkout_date})")
        response = requests.get(url, headers=headers, params=querystring)
        data = response.json()
        
        # --- DEBUGGING: PRINT THE ACTUAL ERROR IF IT FAILS ---
        # This will show up in your terminal if the API rejects the request
        if 'result' not in data:
            print("❌ RAPID API ERROR:", data)
            return pd.DataFrame()
        # ----------------------------------------------------

        hotels = []
        
        # Parsing logic
        for item in data['result']:
            try:
                # Extract relevant data with safe .get() calls
                hotel_name = item.get('hotel_name', 'Unknown Hotel')
                
                # Price is often nested
                price = item.get('min_total_price') 
                
                # Rating
                rating = item.get('review_score')
                
                # Location
                latitude = item.get('latitude')
                longitude = item.get('longitude')
                
                # Amenities placeholder (API specific parsing needed for real list)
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
            except Exception as e:
                continue
        
        print(f"✅ Success! Found {len(hotels)} hotels from Booking.com")    
        return pd.DataFrame(hotels)

    except Exception as e:
        print(f"⚠️ Critical Connection Error: {e}")
        return pd.DataFrame()