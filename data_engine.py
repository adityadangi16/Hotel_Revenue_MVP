import pandas as pd
from amadeus import Client, ResponseError
import config
import rapid_api_engine 
from datetime import date, timedelta 

# Initialize Amadeus Client
amadeus = Client(client_id=config.AMADEUS_API_KEY, client_secret=config.AMADEUS_API_SECRET)

def get_london_data():
    """Fetches live hotel data from Amadeus Test API for London."""
    try:
        hotel_search = amadeus.reference_data.locations.hotels.by_city.get(cityCode='LON')
        if not hotel_search.data: return pd.DataFrame()
        
        hotel_ids = [h['hotelId'] for h in hotel_search.data[:20]] 
        if not hotel_ids: return pd.DataFrame()
        
        price_search = amadeus.shopping.hotel_offers_search.get(hotelIds=','.join(hotel_ids), adults='1')
        
        hotel_list = []
        if price_search.data:
            for offer in price_search.data:
                try:
                    hotel_list.append({
                        "Hotel Name": offer['hotel']['name'],
                        "Price": float(offer['offers'][0]['price']['total']),
                        "Currency": offer['offers'][0]['price']['currency'],
                        "Latitude": float(offer['hotel']['latitude']),
                        "Longitude": float(offer['hotel']['longitude'])
                    })
                except: continue
        return pd.DataFrame(hotel_list)
    except ResponseError as e:
        print(f"Amadeus API Error: {e}")
        return pd.DataFrame()

def load_bengaluru_data(use_live_api=False):
    """
    Loads Bengaluru data.
    If use_live_api is True, it tries RapidAPI.
    Otherwise, it falls back to the CSV (Mock Data).
    """
    if use_live_api:
        # FIX: Look 30 days ahead to find open inventory
        checkin = (date.today() + timedelta(days=30)).strftime("%Y-%m-%d")
        checkout = (date.today() + timedelta(days=31)).strftime("%Y-%m-%d")
        
        print(f"Fetching Live Data from Booking.com for {checkin}...")
        
        # Call the new engine
        df = rapid_api_engine.fetch_live_hotels_rapidapi(
            config.BENGALURU_DEST_ID, 
            checkin, 
            checkout
        )
        
        if not df.empty:
            print(f"✅ Live Data Fetched Successfully! Found {len(df)} hotels.")
            return df
        else:
            print("⚠️ Live Fetch Failed (or empty). Falling back to CSV.")
            # Fall through to CSV logic below
    
    # Fallback to CSV
    try:
        print("Loading local CSV...")
        df = pd.read_csv(config.DATA_FILE)
        return df
    except FileNotFoundError:
        print("Error: CSV file not found.")
        return pd.DataFrame()