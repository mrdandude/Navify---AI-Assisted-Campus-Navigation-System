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
        lon (float): Longitude of the node.
        lat (float): Latitude of the node.
        curr_cost (float): Total cost to reach this node from the start node.
        distance_cost (float): Cost associated with the distance from the initial node.
    """

    def __init__(self, lat, lon, is_entrance, building_id):
        """
        Initializes a Node with longitude and latitude.

        Parameters:
            lon (float): Longitude of the node.
            lat (float): Latitude of the node.
        """

        self.__lon = float(lon)
        self.__lat = float(lat)

        self.__curr_cost = 0.0 # Total current cost
        self.__distance_cost = 0.0 # Cost for distance from initial node

        self.is_entrance = False
        self.building_id = "building id", # ID = -1 if outdoor


    def get_coords(self):
        """
        Returns the coordinates of the node.

        Returns:
            list: A list containing the longitude and latitude of the node.
        """

        return [self.__lon, self.__lat]

    def get_curr_cost(self):
        """
        Returns the current cost to reach this node.

        Returns:
            float: The current cost associated with reaching this node.
        """

        return self.__curr_cost

    def get_distance_cost(self):
        """
        Returns the cost associated with the distance from the initial node.

        Returns:
            float: The cost for distance from the initial node.
        """

        return self.__distance_cost

    def set_total_cost(self, cost):
        """
        Updates the current total cost for the node.

        Parameters:
            cost (float): The new total cost to set for the node.
        """

        self.__curr_cost = cost

    def set_distance_cost(self, new_distance_cost):
        """
        Updates the distance cost for the node.

        Parameters:
            new_distance_cost (float): The new distance cost to set for the node.
        """

        self.__distance_cost = new_distance_cost

    def update_cost(self, goal_heuristic_lon, goal_heuristic_lat):
        """
        Updates the total cost of the node by adding the distance cost and the heuristic
        cost to the goal.

        Parameters:
            goal_heuristic_lon (float): Longitude of the goal node for the heuristic calculation.
            goal_heuristic_lat (float): Latitude of the goal node for the heuristic calculation.
        """

        heuristic_cost = self._heuristic(goal_heuristic_lon, goal_heuristic_lat)
        self.__curr_cost = self.__distance_cost + heuristic_cost

    def _heuristic(self, goal_lon, goal_lat):
        """
        Calculates the heuristic distance to a goal node using the
        Haversine formula.

        Parameters:
            goal_lon (float): Longitude of the goal node.
            goal_lat (float): Latitude of the goal node.

        Returns:
            float: The distance from the current node to the goal node in kilometers.
        """

        # Convert latitude and longitude from degrees to radians
        lon1_rad = math.radians(self.__lon)  # Current longitude
        lat1_rad = math.radians(self.__lat)  # Current latitude
        lon2_rad = math.radians(goal_lon)
        lat2_rad = math.radians(goal_lat)

        # Calculate differences
        delta_lon = lon2_rad - lon1_rad
        delta_lat = lat2_rad - lat1_rad

        # Haversine formula
        a = math.sin(delta_lat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2)**2
        return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))  # Return distance

    # def get_node(self):
    #   return self;
    #     A way to access the private variables only if the other node is in the same building
