import random
import datetime

from services.weather_api import get_environmental_forecast

def calculate_risk_score(city, work_type, night_hours):
    base_risk = 10
    
    env_data = get_environmental_forecast(city, night_hours)
    rain_forecast = env_data["forecast_rain_mm"]
    aqi_forecast = env_data["forecast_aqi"]
    curfew_risk = env_data["chance_of_curfew"]
    
    if rain_forecast > 70: base_risk += 40
    elif rain_forecast > 40: base_risk += 25
    elif rain_forecast > 15: base_risk += 10
        
    if aqi_forecast > 350: base_risk += 30
    elif aqi_forecast > 200: base_risk += 15
        
    if curfew_risk > 10: base_risk += 5
        
    hours_lower = (night_hours or '').lower()
    if hours_lower == "auto":
        current_hour = datetime.datetime.now().hour
        if 22 <= current_hour or current_hour < 6:
            hours_lower = "10pm"
        elif 18 <= current_hour < 22:
            hours_lower = "8pm"
        else:
            hours_lower = "day"

    if "10pm" in hours_lower or "11pm" in hours_lower or "12am" in hours_lower or "midnight" in hours_lower:
        base_risk += 15
    elif "8pm" in hours_lower or "9pm" in hours_lower:
        base_risk += 8
        
    wt_lower = (work_type or '').lower()
    if "food" in wt_lower or "grocery" in wt_lower or "delivery" in wt_lower:
        base_risk += 20
    elif "cab" in wt_lower or "auto" in wt_lower or "car" in wt_lower:
        base_risk -= 15
    elif "security" in wt_lower or "guard" in wt_lower:
        base_risk -= 20
        
    risk_score = int(max(5, min(100, base_risk)))
    
    if risk_score > 70:
        premium = 50
        level = "High"
    elif risk_score > 40:
        premium = 35
        level = "Medium"
    else:
        premium = 20
        level = "Low"
        
    return {
        "score": risk_score,
        "premium_amount": premium,
        "risk_level": level,
        "environmental_factors_considered": {
            "projected_rain_mm": rain_forecast,
            "projected_aqi": aqi_forecast
        }
    }

def detect_fraud(user, current_gps_location, active_policy, recent_claims):
    """ Enhanced Fraud & Anomaly Detection AI Module """
    
    # 1. Verification Anomaly (Identity Fraud Check)
    if user['status'] != 'verified':
        return True, "BLOCK: Identity Unverified. Possible bot or unauthenticated account."
        
    # 2. Location Spoofing / Relocation Fraud Check
    # Validates if the device GPS roughly matches their mathematically insured City.
    if user['location'].lower() != (current_gps_location or '').lower():
        return True, f"BLOCK: Geolocation Mismatch (Registered: {user['location']}, Pinged: {current_gps_location})."
        
    # 3. Policy Integrity Validation
    if not active_policy or active_policy['status'] != 'active':
        return True, "BLOCK: Policy Invalid or Expired."
        
    # 4. Duplicate Claim / Frequency Anomaly (Sybil Attack Logic)
    # Detects if they have been paid out heavily within a recent timeframe.
    if recent_claims:
        latest_claim_time = datetime.datetime.fromisoformat(recent_claims[-1]['timestamp'])
        time_since_last = (datetime.datetime.now() - latest_claim_time).total_seconds()
        
        # For Hackathon purposes, cooldown is strictly 25 seconds instead of real-world 24 hours.
        if time_since_last < 25: 
            return True, "BLOCK: Frequency Anomaly. Payout already disbursed within cooldown window."
            
    # 5. Temporal Risk Manipulation (Insider Tracking)
    # Detects if a user attempts to buy a policy exactly when it starts raining to claim free money.
    policy_start = datetime.datetime.fromisoformat(active_policy['start_time'])
    if (datetime.datetime.now() - policy_start).total_seconds() < 10:
        return True, "BLOCK: Temporal Anomaly. Policy was purchased during an active weather event."
        
    return False, "Clean"
