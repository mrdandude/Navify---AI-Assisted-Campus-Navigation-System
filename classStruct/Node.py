import math
"""
This module uses the math module for mathematical calculations.
It is imported to perform mathematical operations like sin, cos,
sqrt, atan2, and so on.

Imported Modules:
- math: Provides access to mathematical functions and constants.

Usage:
- Use functions like math.sqrt(), math.sin(), and math.cos() for
calculations.
"""

R = 6371.0  # Radius of the Earth in kilometers

class Node:
    """
    Represents a geographical node with latitude and longitude,
    along with cost-related attributes for pathfinding algorithms.

    Attributes:
        x (float): x position of the the node.
        y (float): y position of the node
        g_score (float): Total cost to reach this node from the start node.
        f_Score (float): Cost associated with the distance from the initial node.
        is_entrance (boolean): check if node is an entrance
        building_id (boolean): the id of the building
    """

    def __init__(self, x, y, use_global_coords, is_entrance, building_id, corresponding_entrance_node = None):
        """
        Initializes a Node with longitude and latitude.

        Parameters:
            x (float): x position of the the node.
            y (float): y position of the node
            use_global_coords (boolean): boolean if we are using longditude/latitude or local coordinate system in yards
            curr_cost (float): Total cost to reach this node from the start node.
            distance_cost (float): Cost associated with the distance from the initial node.
            is_entrance (boolean): check if node is an entrance
            building_id (string): the id (name) of the building 
        """

        self.x = x
        self.y = y
        self.use_global_coords = use_global_coords

        self.g_score = float('inf') # Total current cost
        self.f_score = float('inf') # Cost for distance from initial node

        self.building_id = building_id # ID = "Outdoor" if outdoor
        self.is_entrance = is_entrance
        self.corresponding_entrance_node = corresponding_entrance_node # Get the corresponding node to an entrance


    def __eq__(self, other):
        return isinstance(other, Node) and (self.x, self.y) == (other.x, other.y)

    def __hash__(self):
        return hash((self.x, self.y))

    def __lt__(self, other):
        # Needed for heapq when f_scores are equal
        return (self.f_score, self.x, self.y) < (other.f_score, other.x, other.y)

    def update_cost(self, goal_x, goal_y):
        self.f_score = self.g_score + self.heuristic(goal_x, goal_y)

    def heuristic(self, goal_x, goal_y):
        # If using local coordinates use Euclidian distances
        if (not self.use_global_coords):
            return math.sqrt((self.x-goal_x)**2 + (self.y-goal_y)**2)
        
        # Else if using global coordinates calculate distance as below (will be using longditude and latidude)
        return math.sqrt((self.x-goal_x)**2 + (self.y-goal_y)**2)

        # Convert latitude and longitude from degrees to radians
        lon1_rad = math.radians(self.x)  # Current longitude
        lat1_rad = math.radians(self.y)  # Current latitude
        lon2_rad = math.radians(goal_x)
        lat2_rad = math.radians(goal_y)

        # Calculate differences
        delta_lon = lon2_rad - lon1_rad
        delta_lat = lat2_rad - lat1_rad

        # Haversine formula
        a = math.sin(delta_lat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2)**2
        return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))  # Return distance

    # def get_node(self):
    #   return self;
    #     A way to access the private variables only if the other node is in the same building
