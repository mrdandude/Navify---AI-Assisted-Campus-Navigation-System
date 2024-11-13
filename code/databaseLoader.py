import xml.etree.ElementTree as ET
import math
import os
import matplotlib.pyplot as plt
from database import Database
from graph import Node, Edge

class DatabaseInitiator:
    def __init__(self):
        self.nodes_path = 'Code/data/nodes.osm'
        self.edges_path = 'Code/data/ways.osm'

        # Load nodes and edges
        self.nodes, self.entrance_nodes = self.parse_nodes(self.nodes_path)
        self.edges = self.parse_edges(self.edges_path, self.nodes)

        # Keep only the largest connected component
        self.nodes, self.edges = self.filter_largest_component(self.nodes, self.edges)

        # Create the database
        self.database = self.create_database()

        # Optional: Output some information
        self.print_summary()

    @staticmethod
    def compute_time(node1, node2):
        R = 6371000  # Radius of the Earth in meters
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

    def parse_nodes(self, filename):
        tree = ET.parse(filename)
        root = tree.getroot()
        nodes = {}
        entrance_nodes = {}

        for node_elem in root.findall('node'):
            node_id = int(node_elem.get('id'))
            lat = float(node_elem.get('lat'))
            lon = float(node_elem.get('lon'))

            tags = {tag_elem.get('k'): tag_elem.get('v') for tag_elem in node_elem.findall('tag')}
            building_id = tags.get('building', 'Outdoor')
            use_global_coords = True

            node = Node(x=lon, y=lat, use_global_coords=use_global_coords, building_id=building_id)
            if 'entrance' in tags and tags['entrance'] == 'yes':
                entrance_nodes.setdefault(building_id, []).append(node)

            nodes[node_id] = node

        return nodes, entrance_nodes

    def parse_edges(self, filename, nodes):
        tree = ET.parse(filename)
        root = tree.getroot()
        edges = []

        for way_elem in root.findall('way'):
            node_refs = [int(nd_elem.get('ref')) for nd_elem in way_elem.findall('nd')]

            for i in range(len(node_refs) - 1):
                node1_id = node_refs[i]
                node2_id = node_refs[i + 1]
                node1 = nodes.get(node1_id)
                node2 = nodes.get(node2_id)

                if node1 is None or node2 is None:
                    continue

                baseline_weight = self.compute_time(node1, node2)
                edge = Edge(node1=node1, node2=node2, baseline_weight=baseline_weight)
                mirrored_edge = Edge(node1=node2, node2=node1, baseline_weight=baseline_weight)

                edges.append(edge)
                edges.append(mirrored_edge)

        return edges

    def build_adjacency_list(self, nodes, edges):
        adjacency_list = {node: [] for node in nodes.values()}

        for edge in edges:
            node1 = edge.node1
            node2 = edge.node2
            if node1 in adjacency_list and node2 in adjacency_list:
                adjacency_list[node1].append(node2)
                adjacency_list[node2].append(node1)

        return adjacency_list

    def dfs(self, node, adjacency_list, visited, component_nodes):
        stack = [node]
        visited.add(node)
        size = 0

        while stack:
            current_node = stack.pop()
            component_nodes.append(current_node)
            size += 1

            for neighbor in adjacency_list[current_node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)

        return size

    def filter_largest_component(self, nodes, edges):
        adjacency_list = self.build_adjacency_list(nodes, edges)
        visited = set()
        largest_component_nodes = []
        largest_component_size = 0

        for node in nodes.values():
            if node not in visited:
                component_nodes = []
                component_size = self.dfs(node, adjacency_list, visited, component_nodes)

                if component_size > largest_component_size:
                    largest_component_size = component_size
                    largest_component_nodes = component_nodes

        # Filter nodes and edges to include only the largest component
        largest_component_set = set(largest_component_nodes)
        filtered_nodes = {node_id: node for node_id, node in nodes.items() if node in largest_component_set}
        filtered_edges = [edge for edge in edges if edge.node1 in largest_component_set and edge.node2 in largest_component_set]

        return filtered_nodes, filtered_edges

    def create_database(self):
        node_dict = {'Outdoor': list(self.nodes.values())}
        edge_dict = {'Outdoor': self.edges}
        indoor_entrance_dict = {}
        outdoor_entrance_dict = self.entrance_nodes

        return Database(node_dict, edge_dict, indoor_entrance_dict, outdoor_entrance_dict)

    def print_summary(self):
        print("Database has been successfully created.")
        print(f"Total number of nodes in the largest component: {len(self.database.node_dict['Outdoor'])}")
        print(f"Total number of edges in the largest component: {len(self.database.edge_dict['Outdoor'])}")

    def get_database(self):
        return self.database
    
    