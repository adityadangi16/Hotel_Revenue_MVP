def calculate_amenity_score(amenities_str):
    """Calculates a 'Value Score' based on hotel features."""
    if not isinstance(amenities_str, str):
        return 0
    
    score = 0
    # Weighted Points Logic
    if 'POOL' in amenities_str: score += 50
    if 'SPA' in amenities_str: score += 40
    if 'GYM' in amenities_str: score += 30
    if 'AC' in amenities_str: score += 20
    if 'WIFI' in amenities_str: score += 10
    
    return score

def analyze_market(df, user_price, user_rating, user_score):
    """
    Runs the Threat Detection Algorithm on the Data.
    Returns the dataframe with new 'Status', 'Recommended Action', and 'Amenity Score' columns.
    """
    recommendations = []
    actions = []
    comp_scores = []
    
    for index, row in df.iterrows():
        comp_price = row['Price']
        comp_rating = row['Rating']
        comp_amenity_score = calculate_amenity_score(row['Amenities'])
        comp_scores.append(comp_amenity_score)
        
        # --- FILTER 1: IRRELEVANT COMPETITORS ---
        if comp_amenity_score < (user_score - 30):
            status = "IGNORE (Budget Class)"
            action = "Not a direct competitor."
        elif comp_rating < (user_rating - 1.0):
            status = "IGNORE (Low Rating)"
            action = "Guest quality too low."
        elif comp_price > (user_price * 2.5):
            status = "IGNORE (Ultra Luxury)"
            action = "Not a direct competitor."
            
        # --- LOGIC 2: PRICE ELASTICITY (The Senior Logic) ---
        elif comp_price < user_price:
            price_gap = user_price - comp_price
            
            # Case A: Tiny Gap (Ignore)
            if price_gap < 200:
                status = "✅ SAFE (Hold)"
                action = "Gap is small. Your quality wins."
            
            # Case B: Dangerous Gap (React)
            elif price_gap > 500:
                if comp_rating >= (user_rating - 0.2):
                    status = "⚠️ CRITICAL THREAT"
                    action = f"📉 Must drop price to ₹{int(comp_price + 100)}."
                else:
                    status = "⚠️ THREAT"
                    action = "Add Value (Breakfast/Pickup) to justify gap."
            
            # Case C: Moderate Gap
            else:
                status = "⚠️ WATCH"
                action = "Monitor occupancy. Drop if slow."
                
        else:
            status = "✅ SAFE"
            # Senior Tip: Don't just hold. TEST higher prices.
            if (comp_price - user_price) > 1500:
                action = "💰 Opportunity: Test ₹500 increase."
            else:
                action = "Market Leader. Hold Price."
            
        recommendations.append(status)
        actions.append(action)
    
    df['Status'] = recommendations
    df['Recommended Action'] = actions
    df['Amenity Score'] = comp_scores
    return df

def calculate_win_rate(df):
    """Calculates the win rate against relevant competitors."""
    relevant_competitors = df[~df['Status'].str.contains("IGNORE")]
    total_relevant = len(relevant_competitors)
    
    if total_relevant > 0:
        # Count SAFE and WATCH as "Winning" or "Neutral"
        safe_count = len(relevant_competitors[relevant_competitors['Status'].str.contains("SAFE")])
        win_rate = int((safe_count / total_relevant) * 100)
        true_market_avg = relevant_competitors['Price'].mean()
    else:
        win_rate = 100 
        true_market_avg = 0
        
    return win_rate, total_relevant, true_market_avg