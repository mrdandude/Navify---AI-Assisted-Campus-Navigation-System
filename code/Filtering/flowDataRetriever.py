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
    def get_traffic_data(self, query_datetime):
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
        
        return flow_distribution