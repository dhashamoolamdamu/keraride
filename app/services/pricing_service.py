import math
from datetime import datetime

class PricingService:
    # Kerala Market Base Rates (INR)
    BASE_FARE = 50.0 
    RATE_PER_KM = 15.0
    NIGHT_SURGE_MULTIPLIER = 1.25 # 25% extra at night
    
    @staticmethod
    def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """ Returns mathematical distance between two GPS coordinates in Kilometers. """
        R = 6371.0 # Radius of Earth in km
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat / 2) * math.sin(dlat / 2) +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) * math.sin(dlon / 2))
             
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    @classmethod
    def calculate_estimated_fare(cls, pickup_lat: float, pickup_lng: float, dropoff_lat: float, dropoff_lng: float, is_surge_active: bool = False) -> dict:
        """
        Pricing engine: base + distance + surge + night charge
        """
        distance_km = cls.calculate_haversine_distance(pickup_lat, pickup_lng, dropoff_lat, dropoff_lng)
        
        # Base Calculation
        raw_fare = cls.BASE_FARE + (distance_km * cls.RATE_PER_KM)
        
        # Advanced Logic: Time of Day Modifier (Night Charge between 22:00 and 05:00)
        current_hour = datetime.now().hour
        is_night = current_hour >= 22 or current_hour <= 5
        
        multiplier = 1.0
        if is_night:
            multiplier = cls.NIGHT_SURGE_MULTIPLIER
        elif is_surge_active:
            multiplier = 1.5 # Peak traffic surge
            
        final_estimation = round(raw_fare * multiplier, 2)
        
        return {
            "estimated_fare": final_estimation,
            "distance_km": round(distance_km, 2),
            "is_night_charge": is_night,
            "multiplier_applied": multiplier
        }

pricing_service = PricingService()
