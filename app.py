import streamlit as st
import pydeck as pdk
import config
import data_engine as db
import revenue_logic as logic

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Revenue Intelligence Engine", 
    layout="wide",
    page_icon="🏨"
)

# --- 2. SESSION STATE SETUP ---
if 'analysis_active' not in st.session_state:
    st.session_state['analysis_active'] = False

# --- 3. SIDEBAR CONTROLS ---
with st.sidebar:
    st.title("⚙️ Control Panel")
    app_mode = st.radio("Select Operation Mode:", ["Live Tech Proof (London)", "Business Pilot (India)"])
    
    st.divider()
    st.header("🏨 My Hotel Strategy")
    
    # Interactive Inputs
    my_price = st.number_input("My Current Price (₹)", value=config.DEFAULT_PRICE, step=100)
    my_rating = st.slider("My Rating", 1.0, 5.0, config.DEFAULT_RATING, 0.1)
    
    st.caption("Select Your Amenities:")
    has_pool = st.checkbox("Pool (+50)", value=True)
    has_gym = st.checkbox("Gym (+30)", value=True)
    has_ac = st.checkbox("AC (+20)", value=True)
    has_wifi = st.checkbox("WiFi (+10)", value=True)
    
    # Calculate User's Score Dynamically
    my_amenity_str = ""
    if has_pool: my_amenity_str += "POOL "
    if has_gym: my_amenity_str += "GYM "
    if has_ac: my_amenity_str += "AC "
    if has_wifi: my_amenity_str += "WIFI "
    
    my_amenity_score = logic.calculate_amenity_score(my_amenity_str)
    
    st.metric("My Amenity Score", my_amenity_score)
    st.divider()

    # Action Buttons
    if app_mode == "Live Tech Proof (London)":
        st.info("📡 Status: CONNECTED (Amadeus Test API)")
        if st.button("Fetch Live Data"):
            st.session_state['analysis_active'] = True
    else:
        st.success("📊 Status: READY (Bengaluru Data)")
        
        # NEW: Toggle for Live vs CSV
        use_live = st.checkbox("Use Live Booking.com Data", value=False, help="Requires RapidAPI Key")
        
        if st.button("Run Revenue Algorithm"):
            st.session_state['analysis_active'] = True
            st.session_state['use_live'] = use_live

# --- 4. MAIN DASHBOARD LAYOUT ---
st.title("🏨 Hotel Revenue Optimization Engine")

if st.session_state['analysis_active']:
    
    # === LONDON MODE ===
    if app_mode == "Live Tech Proof (London)":
        st.subheader("Global Connectivity Test")
        with st.spinner("Connecting..."):
            df = db.get_london_data()
            if not df.empty:
                st.success(f"Success! Found {len(df)} hotels with live rates.")
                st.dataframe(df)
                st.map(df, latitude='Latitude', longitude='Longitude')
            else:
                st.error("Failed to fetch data. Check your API keys in config.py")

    # === INDIA MODE ===
    elif app_mode == "Business Pilot (India)":
        st.subheader("🇮🇳 Market Pilot: Bengaluru (Koramangala)")
        
        # 1. Get Data (From Data Engine)
        use_live = st.session_state.get('use_live', False)
        
        # Ensure we catch potential API failures gracefully
        if use_live:
            with st.spinner("Connecting to Booking.com Real-Time API..."):
                df_raw = db.load_bengaluru_data(use_live_api=True)
        else:
            df_raw = db.load_bengaluru_data(use_live_api=False)
        
        if not df_raw.empty:
            # Safety Check: Ensure 'Amenities' column exists for logic
            if 'Amenities' not in df_raw.columns:
                df_raw['Amenities'] = "WIFI AC" # Default fallback to prevent crashes

            # 2. Run Logic (From Brain)
            df_blr = logic.analyze_market(df_raw, my_price, my_rating, my_amenity_score)
            win_rate, total_relevant, true_market_avg = logic.calculate_win_rate(df_blr)

            # 3. Display Scorecard
            if win_rate >= 80:
                msg = f"🏆 DOMINANT. You beat {win_rate}% of your DIRECT competitors."
                color = "green"
            elif win_rate >= 50:
                msg = f"⚔️ COMPETITIVE. You beat {win_rate}% of direct competitors."
                color = "orange"
            else:
                msg = f"🛑 LOSING. {100-win_rate}% of competitors offer better value."
                color = "red"

            if color == "green": st.success(msg)
            elif color == "orange": st.warning(msg)
            else: st.error(msg)

            c1, c2, c3 = st.columns(3)
            c1.metric("Your Price", f"₹{my_price}")
            
            if total_relevant > 0:
                c2.metric("True CompSet Avg", f"₹{int(true_market_avg)}")
            else:
                c2.metric("True CompSet Avg", "N/A")
                
            c3.metric("CompSet Win Rate", f"{win_rate}%", help="Against DIRECT competitors only")

            st.divider()

            # 4. Display Report Table
            st.write("### 📋 Competitor Intelligence Report")
            
            # Ensure columns exist before displaying
            available_cols = ['Hotel Name', 'Price', 'Rating', 'Amenity Score', 'Status', 'Recommended Action']
            display_cols = [c for c in available_cols if c in df_blr.columns]
            
            styled_df = df_blr[display_cols].style.map(
                lambda x: 'color: red; font-weight: bold' if 'THREAT' in str(x) else ('color: grey' if 'IGNORE' in str(x) else 'color: green'), 
                subset=['Status']
            )

            st.dataframe(
                styled_df,
                column_config={
                    "Price": st.column_config.NumberColumn(format="₹%d"),
                    "Rating": st.column_config.NumberColumn(
                        label="Rating",
                        format="%.1f ⭐",
                        help="Customer Review Score"
                    ),
                    "Amenity Score": st.column_config.ProgressColumn(
                        label="Amenity Score",
                        format="%d",
                        min_value=0,
                        max_value=150,
                    ),
                },
                use_container_width=True
            )
            
            st.divider()
            
            # 5. Display Map
            st.subheader("📍 Market Intelligence Map")
            map_view = st.radio("Select Map View:", ["📍 Competitor Locations (Pins)", "🔥 Price Surge Heatmap"], horizontal=True)
            
            # Dynamic View State based on data
            if not df_blr.empty:
                mean_lat = df_blr['Latitude'].mean()
                mean_lon = df_blr['Longitude'].mean()
                view_state = pdk.ViewState(longitude=mean_lon, latitude=mean_lat, zoom=13, pitch=0)
            else:
                 view_state = pdk.ViewState(longitude=77.63, latitude=12.94, zoom=13, pitch=0)


            if map_view == "📍 Competitor Locations (Pins)":
                def get_color(status):
                    if 'THREAT' in str(status): return [255, 0, 0, 200]
                    elif 'SAFE' in str(status): return [0, 255, 0, 200]
                    else: return [128, 128, 128, 100] # Grey for Ignored
                
                df_blr['Color'] = df_blr['Status'].apply(get_color)
                layer = pdk.Layer("ScatterplotLayer", df_blr, get_position='[Longitude, Latitude]', get_fill_color='Color', get_radius=150, pickable=True)
                tooltip_settings = {"text": "{Hotel Name}\n₹{Price}\n{Status}"}
            else:
                layer = pdk.Layer("HeatmapLayer", df_blr, get_position='[Longitude, Latitude]', get_weight="Price", opacity=0.8, radius_pixels=50, intensity=1.5, threshold=0.1, color_range=[[0, 255, 0], [255, 255, 0], [255, 165, 0], [255, 0, 0]])
                tooltip_settings = {"text": "High Price Zone"}

            st.pydeck_chart(pdk.Deck(map_style='https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json', initial_view_state=view_state, layers=[layer], tooltip=tooltip_settings))
        else:
             st.error("⚠️ Live Data Fetch Failed. Please check your RapidAPI Key in config.py or try disabling 'Use Live Data' to use CSV.")