# 1. Import the tools we need
from amadeus import Client, ResponseError

# 2. The "Handshake" (Authentication)
# This connects your laptop to Amadeus servers securely.
amadeus = Client(
    client_id='KyBV6ja6pHLD3BqfPFJW1S7jYZkiGZ3w',
    client_secret='jtPOjqXNdlvrAYNE'
)

try:
    # 3. The Request (The "Call")
    # We ask Amadeus: "Give me a list of hotels in London (LON)"
    print("Connecting to Global Server...")
    response = amadeus.reference_data.locations.hotels.by_city.get(cityCode='LON')

    # 4. The Output (The "Response")
    # If successful, we print the raw list of hotels found.
    print(f"Success! Found {len(response.data)} hotels.")
    print(response.data[0]) # Print just the first hotel to verify

except ResponseError as error:
    # 5. The Safety Net
    # If something goes wrong (e.g., bad wifi, wrong key), this prints the error.
    print(f"Error occurred: {error}")