from database import Database
from flowDataRetriever import flowDataRetriever
from get_crime_data import haversine, get_multiplier


class WeightCalculator:

    def __init__(self, database):
        self.database = database
        self.flow_factor = 0.01
        self.rain_factor = 0.1
        self.biking_factor = 2 
    
    def update_traffic_weights(self):
        flow_data_collector = flowDataRetriever()
        flows = flow_data_collector.get_traffic_data()
        flow_polygons = flow_data_collector.get_flow_poly_coords()
        relevant_edges = self.database.get_edges_within_polygons(flow_polygons)

        for i in range(len(relevant_edges)):
            for edge in relevant_edges:
                edge.weight += self.flow_factor * edge.baslineweight * flows[i]
    
    # New method to update edge weights based on crime data
    # Updated method to update edge weights based on crime data
    def update_safety_weight(self, safetyMode):

        if not safetyMode:
            return

        for edge_type, edge_list in self.database.edge_dict.items():
            for edge in edge_list:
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
                    edge.weight *= crime_multiplier  # Adjust weight by multiplier
