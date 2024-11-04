import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter
import os

# Load the data from the Excel file, including both time and value columns
df = pd.read_excel(
    'Code/data/bikeData.xlsx',
    usecols="A,D",
    skiprows=3,
    nrows=2881,
    header=None
)
df.columns = ["Time", "Value"]  # Name the columns for easier reference

# Convert values to a numpy array for smoothing
data_array = df["Value"].to_numpy()

# Define the window length and polynomial order
window_length = 51  # Adjust this to control the smoothing level (must be an odd number)
poly_order = 3      # Adjust to control the fitting of the local polynomial

# Apply the Savitzky-Golay filter for smoothing
smoothed_data = savgol_filter(data_array, window_length=window_length, polyorder=poly_order)

# Ensure no negative values
smoothed_data = np.maximum(smoothed_data, 0)  # Set any negative values to zero

# Plot the original and smoothed data
plt.figure(figsize=(12, 6))
plt.plot(data_array, label='Original Data', alpha=0.6)
plt.plot(smoothed_data, label='Smoothed Data (Positive Only)', color='red')
plt.xlabel('Sample Index')
plt.ylabel('Value')
plt.legend()
plt.title('Original vs Smoothed Data (No Negative Values)')
plt.show()

# Define the filename for the CSV
csv_filename = 'Code/data/dailyBikeData.csv'

# Check if the CSV file already exists
if not os.path.isfile(csv_filename):
    # Create a DataFrame with time and smoothed data
    smoothed_df = pd.DataFrame({
        "Time": df["Time"],
        "BikeCount": smoothed_data
    })

    # Save the DataFrame to CSV
    smoothed_df.to_csv(csv_filename, index=False)
    output = "CSV file created successfully."
else:
    output = "CSV file already exists."

