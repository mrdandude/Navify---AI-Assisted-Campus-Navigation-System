from database import Database
from flowDataRetriever import flowDataRetriever
from get_crime_data import haversine, get_multiplier
import math
from weatherDataRetriever import get_weather_data
import time


class WeightCalculator:
    def __init__(self):
        self.flow_factor = 0.01
        self.rain_factor = 1
        self.biking_factor = 1  
        self.crime_factor = 1
    
    def reset_weights(self, database):
        for edge in database.get_all_edges():
            edge.weight = edge.baseline_weight
        return
    
    # Transport mode = "bike" or "walk", safety_mode = True
    def calculate_weights(self, database, transport_mode, safety_mode):
        self.reset_weights(database)
        self.update_transportation_weights(database, transport_mode)
        self.update_traffic_weights(database)
        self.update_safety_weights(database, safety_mode)
        self.update_weather_weights(database)
        return

    def update_transportation_weights(self, database, transport_mode):
        if transport_mode == False:
            return 
        elif transport_mode == True: # We are biking
            for edge in database.get_edges("Outdoor"): 
                edge.weight *= self.biking_factor
            return

    def update_traffic_weights(self, database):
        flow_data_collector = flowDataRetriever()
        flows = flow_data_collector.get_traffic_data()
        flow_polygons = flow_data_collector.get_flow_poly_coords()
        relevant_edges = database.get_edges_within_polygons(flow_polygons)
        for i in range(len(relevant_edges)-4):
            for edge in relevant_edges[i]:
                edge.weight += self.flow_factor * edge.baseline_weight * flows[i]

    def update_weather_weights(self, database):
        current_wind_speed_10m, current_wind_direction_10m, current_precipitation = get_weather_data(121.75412639535978, 38.54100201651368)
        for edge in database.get_edges("Outdoor"):
            node1_x, node1_y = edge.node1.x, edge.node1.y
            node2_x, node2_y = edge.node2.x, edge.node2.y
            travel_direction = math.atan2(node2_y - node1_y, node2_x - node1_x)
            rain_slowdown = 0
            wind_adjustment = 0
            if(current_wind_speed_10m >= 5): # Wind speed is only noticeable when it's >=5 mph
                wind_angle = math.radians(current_wind_direction_10m - travel_direction)
                wind_adjustment = 0.5 * current_wind_speed_10m * math.cos(wind_angle)

            if(current_precipitation < 0.01): # If precipitation < 0.01, travel speed is unaffected
                if(current_precipitation >= 0.01 and current_precipitation <= 0.1): # Light rain (slow down by 10% of baseline speed)
                    rain_slowdown = 0.1
                elif(current_precipitation > 0.1 and current_precipitation <= 0.3): # Moderate rain (slow down by 20% of baseline speed)
                    rain_slowdown = 0.2
                elif(current_precipitation > 0.3 and current_precipitation <= 2): # Heavy rain (slow down by 30%)
                    rain_slowdown = 0.3
                else: # Violent rain (slow down by 50%)
                    rain_slowdown = 0.5 

            edge.weight += self.rain_factor * edge.baseline_weight * wind_adjustment * rain_slowdown
    
    # New method to update edge weights based on crime data
    # Updated method to update edge weights based on crime data
    def update_safety_weights(self, database, safetyMode):
        if not safetyMode:
            return

        for edge in database.get_edges("Outdoor"):
            # Get coordinates from node1 and node2 (start and end nodes)
            node1 = edge.node1
            node2 = edge.node2

            # Use y for latitude and x for longitude
            midpoint_lat = (node1.y + node2.y) / 2
            midpoint_lon = (node1.x + node2.x) / 2

            # Get crime multiplier at the midpoint
            crime_multiplier = get_multiplier(midpoint_lat, midpoint_lon)

            # Update edge weight
            if crime_multiplier is not None:
                edge.weight += self.crime_factor * edge.baseline_weight * crime_multiplier  # Adjust weight by multiplier
