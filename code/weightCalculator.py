from database import Database
from flowDataRetriever import flowDataRetriever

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

        

