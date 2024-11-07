import math

class Database:
    def __init__(self, node_dict, edge_dict, indoor_entrance_dict, outdoor_entrance_dict):
        self.node_dict = node_dict
        self.edge_dict = edge_dict
        self.indoor_entrance_dict = indoor_entrance_dict
        self.outdoor_entrance_dict = outdoor_entrance_dict

    # Returns nodes and edges for a specific building
    def get_building_graph(self, building_id):
        return self.node_dict.get(building_id, []), self.edge_dict.get(building_id, [])

    # Returns indoor and outdoor entrances
    def get_building_entrances(self, building_id):
        indoor = self.indoor_entrance_dict.get(building_id, [])
        outdoor = self.outdoor_entrance_dict.get(building_id, [])
        return indoor, outdoor

    # Get the indoor entrance node from outdoor and vice versa
    def get_corresponding_entrance(self, node):
        # If it is an indoor node return the outdoor one and vice versa
        if not self.is_entrance(node):
            return node
        building_id = node.building_id
        if node in self.indoor_entrance_dict.get(building_id, []):
            index = self.indoor_entrance_dict[building_id].index(node)
            return self.outdoor_entrance_dict[building_id][index]
        elif node in self.outdoor_entrance_dict.get(building_id, []):
            index = self.outdoor_entrance_dict[building_id].index(node)
            return self.indoor_entrance_dict[building_id][index]
        else:
            return node

    def is_entrance(self, node):
        building_id = node.building_id
        if building_id not in self.indoor_entrance_dict:
            return False
        return node in self.indoor_entrance_dict.get(building_id, []) or node in self.outdoor_entrance_dict.get(building_id, [])

    def get_edges_within_polygons(self, polygons):
        """
        Given a list of polygons (each polygon is a list of [longitude, latitude] coordinates),
        return a list of lists, where each inner list contains the edges from
        'Outdoor' that are within the corresponding polygon.
        An edge is considered within a polygon if both its nodes are inside the polygon.
        
        Parameters:
            polygons (List[List[List[float]]]): A list of polygons, each defined by a list of [longitude, latitude] coordinates.
        
        Returns:
            List[List[Edge]]: A list where each element is a list of Edge instances within the corresponding polygon.
        """
        outdoor_nodes = self.node_dict["Outdoor"]
        outdoor_edges = self.edge_dict["Outdoor"]
        result = []

        for polygon_index, polygon_coords in enumerate(polygons):
            if not polygon_coords:
                result.append([])
                continue

            # Extract latitudes to compute central latitude
            latitudes = [coord[1] for coord in polygon_coords]
            central_latitude = sum(latitudes) / len(latitudes)
            central_latitude_rad = math.radians(central_latitude)

            # Approximate meters per degree latitude and longitude
            meters_per_degree_latitude = 111320  # Average value
            meters_per_degree_longitude = 111320 * math.cos(central_latitude_rad)

            # Function to convert longitude and latitude to x and y in meters
            def lon_lat_to_xy(lon, lat):
                x = lon * meters_per_degree_longitude
                y = lat * meters_per_degree_latitude
                return x, y

            # Convert polygon coordinates to projected coordinates
            projected_polygon = [lon_lat_to_xy(lon, lat) for lon, lat in polygon_coords]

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
            for node in outdoor_nodes:
                x, y = lon_lat_to_xy(node.x, node.y)
                if point_in_polygon(x, y, projected_polygon):
                    nodes_inside_set.add(node)

            # Collect edges where both nodes are inside the polygon
            inside_edges = []
            for edge in outdoor_edges:
                if edge.node1 in nodes_inside_set and edge.node2 in nodes_inside_set:
                    inside_edges.append(edge)

            result.append(inside_edges)

        return result