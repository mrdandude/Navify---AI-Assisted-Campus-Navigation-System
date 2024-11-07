import xml.etree.ElementTree as ET
import math
import os
from database import Database
from graph import Node, Edge

# Example how to initate the database
#db_initiator = DatabaseInitiator()
#database = db_initiator.get_database()

class DatabaseInitiator:
    def __init__(self):
        # Initialize paths
        self.current_dir = os.path.dirname(os.path.realpath(__file__))
        self.nodes_path = os.path.abspath(os.path.join(self.current_dir, '..', '..', 'data', 'nodes.osm'))
        self.edges_path = os.path.abspath(os.path.join(self.current_dir, '..', '..', 'data', 'ways.osm'))
        
        # Load nodes and edges
        self.nodes, self.entrance_nodes = self.parse_nodes(self.nodes_path)
        self.edges = self.parse_edges(self.edges_path, self.nodes)
        
        # Create the database
        self.database = self.create_database()
        
        # Optional: Output some information
        self.print_summary()

    # Function to compute the time between two nodes using the Haversine formula
    @staticmethod
    def compute_time(node1, node2):
        # Radius of the Earth in meters
        R = 6371000
        lat1 = math.radians(node1.y)
        lon1 = math.radians(node1.x)
        lat2 = math.radians(node2.y)
        lon2 = math.radians(node2.x)
        delta_lat = lat2 - lat1
        delta_lon = lon2 - lon1
        a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        distance = R * c
        walking_speed = 1.4  # Average walking speed in m/s
        return distance / walking_speed

    # Function to parse nodes.osm and create Node instances
    def parse_nodes(self, filename):
        tree = ET.parse(filename)
        root = tree.getroot()
        nodes = {}  # Mapping from node ID to Node instance
        entrance_nodes = {}  # Mapping from building name to list of entrance Nodes

        for node_elem in root.findall('node'):
            node_id = int(node_elem.get('id'))
            lat = float(node_elem.get('lat'))
            lon = float(node_elem.get('lon'))

            tags = {}
            for tag_elem in node_elem.findall('tag'):
                k = tag_elem.get('k')
                v = tag_elem.get('v')
                tags[k] = v

            # Default building_id and use_global_coords
            building_id = 'Outdoor'
            use_global_coords = True

            # Check if the node is an entrance
            if 'entrance' in tags and tags['entrance'] == 'yes':
                if 'building' in tags:
                    building_id = tags['building']
                else:
                    building_id = 'UnknownBuilding'  # Fallback if building name is missing

                # Create the Node with the building name as building_id
                node = Node(x=lon, y=lat, use_global_coords=use_global_coords, building_id=building_id)

                # Add the entrance node to the entrance_nodes dictionary
                entrance_nodes.setdefault(building_id, []).append(node)
            else:
                # Create the Node with building_id as 'Outdoor'
                node = Node(x=lon, y=lat, use_global_coords=use_global_coords, building_id=building_id)

            # Store the node in the nodes dictionary
            nodes[node_id] = node

        return nodes, entrance_nodes

    # Function to parse edges.osm (ways.osm) and create Edge instances
    def parse_edges(self, filename, nodes):
        tree = ET.parse(filename)
        root = tree.getroot()
        edges = []

        for way_elem in root.findall('way'):
            node_refs = [int(nd_elem.get('ref')) for nd_elem in way_elem.findall('nd')]

            # Create edges between consecutive nodes in the way
            for i in range(len(node_refs) - 1):
                node1_id = node_refs[i]
                node2_id = node_refs[i + 1]
                node1 = nodes.get(node1_id)
                node2 = nodes.get(node2_id)

                if node1 is None or node2 is None:
                    # Skip if the node is not found
                    continue

                # Compute the baseline_weight as the distance between nodes
                baseline_weight = self.compute_time(node1, node2)

                # Create the Edge instance
                edge = Edge(node1=node1, node2=node2, baseline_weight=baseline_weight)
                edges.append(edge)

        return edges

    # Function to create the Database instance
    def create_database(self):
        # Create node_dict with a single key 'Outdoor'
        node_dict = {'Outdoor': list(self.nodes.values())}

        # Create edge_dict with a single key 'Outdoor'
        edge_dict = {'Outdoor': self.edges}

        # Initialize indoor_entrance_dict as empty
        indoor_entrance_dict = {}

        # Use entrance_nodes as outdoor_entrance_dict
        outdoor_entrance_dict = self.entrance_nodes

        # Create and return the Database instance
        return Database(node_dict, edge_dict, indoor_entrance_dict, outdoor_entrance_dict)

    # Optional: Method to print summary information
    def print_summary(self):
        print("Database has been successfully created.")
        print(f"Total number of outdoor nodes: {len(self.database.node_dict['Outdoor'])}")
        print(f"Total number of outdoor edges: {len(self.database.edge_dict['Outdoor'])}")
        print(f"Buildings with entrances: {list(self.database.outdoor_entrance_dict.keys())}")

    # Method to get the loaded database
    def get_database(self):
        return self.database

