import config
import rapid_api_engine
from datetime import date, timedelta

# 1. Define dates for next week (Safe window)
checkin = (date.today() + timedelta(days=7)).strftime("%Y-%m-%d")
checkout = (date.today() + timedelta(days=8)).strftime("%Y-%m-%d")

print(f"--- STARTING API TEST ---")
print(f"Testing Key: {config.RAPID_API_KEY[:5]}... (Hidden)")
print(f"Target City ID: {config.BENGALURU_DEST_ID}")
print(f"Dates: {checkin} to {checkout}")

# 2. Call the function directly
try:
    df = rapid_api_engine.fetch_live_hotels_rapidapi(
        config.BENGALURU_DEST_ID, 
        checkin, 
        checkout
    )

    # 3. Check results
    if not df.empty:
        print("\n✅ SUCCESS! API is working.")
        print(f"Found {len(df)} hotels.")
        print("First 3 hotels found:")
        print(df[['Hotel Name', 'Price']].head(3))
    else:
        print("\n❌ FAILURE. API returned no data.")
        print("Check the prints above for the exact error message.")

except Exception as e:
    print(f"\n❌ CRASHED. Error: {e}")