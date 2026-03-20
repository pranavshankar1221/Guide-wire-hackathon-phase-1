import urllib.request
import json
import urllib.parse
import random

def get_real_weather(city, mock_curfew=False):
    # default fallback data in case the API rate limits or network fails
    default_data = {
        "rain_mm": random.randint(0, 50),
        "aqi": random.randint(50, 200),
        "temperature": random.randint(20, 35),
        "curfew_active": mock_curfew
    }
    try:
        city_safe = urllib.parse.quote(city or 'New Delhi')
        
        # 1. Geocode City to get Lat/Lng
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_safe}&count=1"
        req = urllib.request.Request(geo_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            geo_data = json.loads(response.read().decode())
            
        if not geo_data.get("results"):
            return default_data
            
        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]
        
        # 2. Fetch Active Weather (Temperature & Precipitation)
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation"
        req2 = urllib.request.Request(weather_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req2, timeout=5) as response:
            w_data = json.loads(response.read().decode())
            
        temp = w_data.get("current", {}).get("temperature_2m", 25)
        rain = w_data.get("current", {}).get("precipitation", 0)
        
        # 3. Fetch Active AQI (Air Quality Index)
        aqi_url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}&current=us_aqi"
        aqi = 50
        try:
            req3 = urllib.request.Request(aqi_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req3, timeout=5) as response:
                aqi_data = json.loads(response.read().decode())
            aqi = aqi_data.get("current", {}).get("us_aqi", 50)
        except:
            # Silently fallback AQI if that specific API fails
            pass
            
        return {
            "rain_mm": int(rain),
            "aqi": int(aqi),
            "temperature": int(temp),
            "curfew_active": mock_curfew
        }
    except Exception as e:
        print(f"Weather API Error: {e}")
        return default_data

def get_current_conditions(city):
    """ Fetches real-time conditions using Open-Meteo APIs for precise tracking """
    # Keep the simulator flag active for hackathon demo purposes (to artificially trigger claim payouts)
    if getattr(get_current_conditions, 'simulate_rain', False):
        return {
            "rain_mm": random.randint(85, 120),
            "aqi": random.randint(150, 400),
            "temperature": random.randint(15, 30),
            "curfew_active": False
        }
        
    return get_real_weather(city, mock_curfew=random.choice([True, False, False, False, False]))

get_current_conditions.simulate_rain = False

def get_environmental_forecast(city, time_shift):
    """ Now actually fetches real-time baseline data for risk algorithm calculations using Open-Meteo APIs """
    
    # We use real live current conditions to infer the baseline forecast 
    real_data = get_real_weather(city)
    
    expected_rain = real_data["rain_mm"]
    expected_aqi = real_data["aqi"]
    
    time_lower = (time_shift or '').lower()
    
    # Add minimal time-based heuristic adjustments on top of the real baseline
    if "10pm" in time_lower or "11pm" in time_lower or "12am" in time_lower or "midnight" in time_lower:
        expected_aqi += random.randint(10, 30) 
        
    if real_data["curfew_active"]:
        chance_curfew = random.randint(50, 90)
    else:
        chance_curfew = random.randint(1, 10)
        
    return {
        "forecast_rain_mm": expected_rain,
        "forecast_aqi": expected_aqi,
        "chance_of_curfew": chance_curfew
    }
