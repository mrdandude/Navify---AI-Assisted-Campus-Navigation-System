import numpy as np
import pandas as pd
from datetime import datetime

class flowDataRetriever:
    def __init__(self):
        # Load the eigenvector as complex numbers
        self.eigenvector = np.loadtxt('data/eigenvector.txt', dtype=complex)
        
        # Load flows_df
        self.flows_df = pd.read_csv('data/processedBikeData.csv')
        
        # Ensure the 'Time' column is in datetime format for accurate comparisons
        self.flows_df['Time'] = pd.to_datetime(self.flows_df['Time'], format='%H:%M:%S').dt.time

    # Input can be made like: query_datetime = datetime.strptime("2023-11-06 08:00:00", "%Y-%m-%d %H:%M:%S")
    def get_traffic_data(self):
        # Get the current datetime
        query_datetime = pd.to_datetime(datetime.now())
        
        # Extract the day name and time from query_datetime
        day_name = query_datetime.strftime('%A')  # Get the weekday (e.g., 'Sunday')
        query_time = query_datetime.round('H').time()  # Round to nearest hour and keep time only
        
        # Check if the weekday column exists in the DataFrame
        if day_name not in self.flows_df.columns:
            raise ValueError(f"Column for '{day_name}' does not exist in the DataFrame.")

        # Find the row with the closest time
        time_diffs = self.flows_df['Time'].apply(lambda t: abs(pd.Timestamp.combine(query_datetime.date(), t) - pd.Timestamp.combine(query_datetime.date(), query_time)))
        closest_idx = time_diffs.idxmin()
        known_flow = self.flows_df.loc[closest_idx, day_name]

        # Set the known index as 8 (for 3rd street)
        known_index = 8

        # Calculate the scaling factor based on the known flow
        scaling_factor = known_flow / self.eigenvector[known_index]
        
        # Calculate the flow distribution using the scaling factor
        flow_distribution = np.real(self.eigenvector * scaling_factor)  # Ensure the result is real
        
        # Helper function to get average flows on the edge
        def av_flow(index1, index2):
            return (flow_distribution[index1] + flow_distribution[index2])/2
        
        edge_flows = [av_flow(1,5), av_flow(4,5), av_flow(5,6), av_flow(6,7), av_flow(7,8),
                      av_flow(8,9), av_flow(4, 22), av_flow(5,14), av_flow(6,10),av_flow(7,11),
                      av_flow(8,12), av_flow(10,15),av_flow(11,16), av_flow(14,15),av_flow(15,16), 
                      av_flow(14, 24), av_flow(15,17),av_flow(16,18), av_flow(17,18), 
                      av_flow(18,19), av_flow(22,23), av_flow(23, 24), av_flow(24, 25), av_flow(25, 26),
                      av_flow(26, 27), av_flow(27, 28), av_flow(23, 30), av_flow(25, 31), av_flow(26, 32),
                      av_flow(30, 31),av_flow(31,32), av_flow(30, 35), av_flow(32, 36), av_flow(35, 36)]

        return edge_flows
    
    def get_flow_poly_coords(self):
        pass