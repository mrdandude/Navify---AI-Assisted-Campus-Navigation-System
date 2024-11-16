import math
import matplotlib.pyplot as plt

class Database:
    def __init__(self, adjacency_dict, indoor_entrance_dict, outdoor_entrance_dict, corresponding_node):
        self.adjacency_dict = adjacency_dict
        self.indoor_entrance_dict = indoor_entrance_dict
        self.outdoor_entrance_dict = outdoor_entrance_dict
        self.corresponding_node = corresponding_node

    # Returns adjacency list for a specific building
    def get_building_adjacency_list(self, building_id):
        return self.adjacency_dict.get(building_id, {})

    # Returns indoor and outdoor entrances
    def get_building_entrances(self, building_id):
        indoor = self.indoor_entrance_dict.get(building_id, [])
        outdoor = self.outdoor_entrance_dict.get(building_id, [])
        return indoor, outdoor

    # Get the indoor entrance node from outdoor and vice versa
    def get_corresponding_entrance(self, node):
        # Return the corresponding node from self.corresponding_node
        return self.corresponding_node.get(node, node)

    def is_entrance(self, node):
        building_id = node.building_id
        if building_id not in self.indoor_entrance_dict and building_id not in self.outdoor_entrance_dict:
            return False
        return node in self.indoor_entrance_dict.get(building_id, []) or node in self.outdoor_entrance_dict.get(building_id, [])

    def get_edges(self, building_id):
        if building_id not in self.adjacency_dict:
            print(f"Building ID '{building_id}' not found in the adjacency dictionary.")
            return []

        adjacency_list = self.adjacency_dict[building_id]
        edges_set = set()  # To keep track of unique edges
        edges_list = []

        for node, neighbors in adjacency_list.items():
            for neighbor, edge in neighbors:
                # Create a tuple representation of the edge to check uniqueness
                edge_tuple = (min(edge.node1, edge.node2), max(edge.node1, edge.node2))

                if edge_tuple not in edges_set:
                    edges_set.add(edge_tuple)
                    edges_list.append(edge)

        return edges_list
    
    def get_all_edges(self):
        edges_set = set()
        edges_list = []

        # Iterate through all buildings in the adjacency dictionary
        for building_id, adjacency_list in self.adjacency_dict.items():
            for node, neighbors in adjacency_list.items():
                for neighbor, edge in neighbors:
                    # Use a tuple representation to ensure uniqueness (undirected graph)
                    edge_tuple = (min(edge.node1, edge.node2), max(edge.node1, edge.node2))
                    if edge_tuple not in edges_set:
                        edges_set.add(edge_tuple)
                        edges_list.append(edge)

        return edges_list
    
    def get_edges_within_polygons(self, polygons):
        """
        Given a list of polygons (each polygon is a list of [latitude, longitude] coordinates),
        return a list of lists, where each inner list contains the edges from
        'Outdoor' that are within the corresponding polygon.
        An edge is considered within a polygon if both its nodes are inside the polygon.
        
        Parameters:
            polygons (List[List[List[float]]]): A list of polygons, each defined by a list of [latitude, longitude] coordinates.
        
        Returns:
            List[List[Edge]]: A list where each element is a list of Edge instances within the corresponding polygon.
        """
        # Get all outdoor edges
        outdoor_edges = self.get_edges("Outdoor")
        
        result = []

        # Collect all nodes from the edges
        all_nodes = set()
        for edge in outdoor_edges:
            all_nodes.add(edge.node1)
            all_nodes.add(edge.node2)

        # For each polygon
        for polygon_coords in polygons:
            if not polygon_coords:
                result.append([])
                continue

            # Extract latitudes to compute central latitude
            latitudes = [coord[0] for coord in polygon_coords]  # coord[0] is latitude
            central_latitude = sum(latitudes) / len(latitudes)
            central_latitude_rad = math.radians(central_latitude)

            # Approximate meters per degree latitude and longitude
            meters_per_degree_latitude = 111320  # Average value
            meters_per_degree_longitude = 111320 * math.cos(central_latitude_rad)

            # Function to convert latitude and longitude to x and y in meters
            def lat_lon_to_xy(lat, lon):
                x = lon * meters_per_degree_longitude
                y = lat * meters_per_degree_latitude
                return x, y

            # Convert polygon coordinates to projected coordinates
            projected_polygon = [lat_lon_to_xy(lat, lon) for lat, lon in polygon_coords]

            # Function to determine if a point is inside the polygon using ray casting
            def point_in_polygon(x, y, poly):
                num = len(poly)
                j = num - 1
                inside = False
                for i in range(num):
                    xi, yi = poly[i]
                    xj, yj = poly[j]
                    if ((yi > y) != (yj > y)):
                        x_intersect = (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi
                        if x < x_intersect:
                            inside = not inside
                    j = i
                return inside

            # Precompute which nodes are inside the polygon for efficiency
            nodes_inside_set = set()
            for node in all_nodes:
                # Node coordinates are in (x=longitude, y=latitude)
                x, y = lat_lon_to_xy(node.y, node.x)  # node.y is latitude, node.x is longitude
                if point_in_polygon(x, y, projected_polygon):
                    nodes_inside_set.add(node)

            # Collect edges where both nodes are inside the polygon
            inside_edges = []
            for edge in outdoor_edges:
                if edge.node1 in nodes_inside_set and edge.node2 in nodes_inside_set:
                    inside_edges.append(edge)

            result.append(inside_edges)

        return result


    def plot_outdoor(self, step_delay=0.00001, show_incrementally=True, path_nodes=None):
        """
        Plot the largest connected component of the outdoor section and highlight a specified path.

        Parameters:
        - step_delay (float): Delay in seconds between plotting steps (for iterative visualization).
        - show_incrementally (bool): Whether to show the plot incrementally.
        - path_nodes (list): A list of nodes to be highlighted in green (representing the shortest path).
        """
        outdoor_adjacency = self.adjacency_dict.get('Outdoor', {})
        path_nodes = set(path_nodes or [])

        # Initialize the plot
        plt.figure(figsize=(12, 8))
        plt.title("Largest Connected Component of Outdoor Section with Shortest Path Highlighted")
        plt.xlabel("Longitude")
        plt.ylabel("Latitude")

        # Extract node coordinates
        nodes = list(outdoor_adjacency.keys())
        node_x = [node.x for node in nodes]
        node_y = [node.y for node in nodes]

        # Plot all nodes
        plt.scatter(node_x, node_y, s=10, color='blue', label='Nodes')

        # Highlight the nodes in the shortest path (green)
        path_x = [node.x for node in nodes if node in path_nodes]
        path_y = [node.y for node in nodes if node in path_nodes]
        plt.scatter(path_x, path_y, s=50, color='green', label='Shortest Path Nodes')

        # Keep track of plotted edges to avoid duplicates
        plotted_edges = set()

        # Iteratively plot the edges
        for node in outdoor_adjacency:
            for neighbor, edge in outdoor_adjacency[node]:
                # Create a unique identifier for the edge to prevent duplicates
                edge_id = frozenset([node, neighbor])
                if edge_id in plotted_edges:
                    continue
                plotted_edges.add(edge_id)

                plt.plot([node.x, neighbor.x], [node.y, neighbor.y], color='gray', linewidth=0.5)

                if show_incrementally:
                    plt.pause(step_delay)

        # Display the plot
        plt.legend()
        plt.grid()
        plt.show()
