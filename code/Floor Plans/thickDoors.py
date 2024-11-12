import cv2
import numpy as np
import matplotlib.pyplot as plt
import random
from collections import deque
import time

# File paths for the uploaded images
floorplan_image_path = "code/Floor Plans/DeathStarFirstFloor.png"

def load_image(file_path):
    """
    Loads an image from the specified file path.
    
    Args:
        file_path (str): Path to the image file.
        
    Returns:
        numpy.ndarray: Loaded image.
        
    Raises:
        ValueError: If the image fails to load.
    """
    image = cv2.imread(file_path)
    if image is None:
        raise ValueError("Failed to load the image. Check the file path.")
    return image

def convert_to_binary_matrix(image):
    """
    Converts a BGR image to a binary image using grayscale conversion and thresholding.
    
    Args:
        image (numpy.ndarray): Input BGR image.
        
    Returns:
        numpy.ndarray: Binary image with pixels as 0 or 255.
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    # Apply binary thresholding (invert the binary image)
    _, binary = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
    return binary

def expand_pixels_with_5x5_neighborhood(binary_image):
    """
    Expands all pixels with value 1 by filling a 5x5 neighborhood around each pixel with 1s.
    
    Args:
        binary_image (numpy.ndarray): Input binary image (0 or 255).
        
    Returns:
        numpy.ndarray: Expanded binary image with a 5x5 neighborhood filled around each 1 pixel.
    """
    # Create a 3x3 structuring element of 1s
    kernel = np.ones((5, 5), dtype=np.uint8)
    
    # Apply morphological dilation using the 3x3 kernel
    expanded_image = cv2.dilate(binary_image, kernel, iterations=1)
    
    return expanded_image

def remove_thin_walls(binary_image, thickness_threshold=3):
    """
    Removes thin wall regions thinner than the specified thickness threshold while keeping thick walls.
    
    Args:
        binary_image (numpy.ndarray): Input binary image (0 or 255). Walls are 255, background is 0.
        thickness_threshold (int): Thickness threshold.
        
    Returns:
        numpy.ndarray: Binary image with thin walls removed.
    """
    # Compute the distance transform
    distance_transform = cv2.distanceTransform(binary_image, cv2.DIST_L2, 5)
    
    # Calculate the maximum distance corresponding to thin walls
    max_distance = (thickness_threshold - 1) / 2.0
    
    # Threshold the distance transform to find thin regions
    _, thin_regions = cv2.threshold(distance_transform, max_distance, 255, cv2.THRESH_BINARY_INV)
    thin_regions = thin_regions.astype(np.uint8)
    
    # Invert thin_regions to get a mask of thick regions
    thick_regions = cv2.bitwise_not(thin_regions)
    
    # Mask the original binary image to keep only thick walls
    thick_walls = cv2.bitwise_and(binary_image, binary_image, mask=thick_regions)
    
    return thick_walls

def plot_image_interactive(image, title):
    """
    Plots a grayscale image using Matplotlib with interactive features (zoom and pan enabled).
    
    Args:
        image (numpy.ndarray): Image to plot.
        title (str): Title of the plot.
    """
    # Enable interactive mode
    plt.ion()
    fig, ax = plt.subplots(figsize=(12, 12))
    ax.imshow(255 - image, cmap='gray')
    ax.set_title(title)
    ax.axis('off')

    # Enable zoom and pan
    plt.show()

    # Keep the plot open for interaction
    input("Press Enter to close the plot and continue...")


def main():
    start_time = time.time()

    # Load the image
    image = load_image(floorplan_image_path)

    # Convert to binary image
    binary_image = convert_to_binary_matrix(image)
    
    # Expand all pixels with a 5x5 neighborhood of 1s
    expanded_image = expand_pixels_with_5x5_neighborhood(binary_image)
    
    # Remove thin parts of the walls
    thick_walls = remove_thin_walls(expanded_image, thickness_threshold=8)
    
    # Plot the original expanded image and the image after removing thin walls
    plot_image_interactive(expanded_image, "Expanded Image with 5x5 Neighborhood")
    plot_image_interactive(thick_walls, "Thick Walls (Thin Parts Removed)")
    
    end_time = time.time()
    print("Processing time:", end_time - start_time, "seconds")

if __name__ == "__main__":
    main()
