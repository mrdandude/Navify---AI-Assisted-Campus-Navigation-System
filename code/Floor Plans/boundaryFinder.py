import cv2
import numpy as np

def find_floor_plan_outline(image_path, 
                            kernel_size=100, 
                            epsilon_ratio=0.01, 
                            display=False):
    """
    Finds the outer outline of a floor plan image and returns it as a polygon.

    Parameters:
    - image_path (str): Path to the input floor plan PNG image.
    - threshold (int): Threshold value for binary conversion. Default is 127.
    - kernel_size (int): Size of the kernel for morphological operations. Default is 5.
    - epsilon_ratio (float): Approximation accuracy as a ratio of the contour perimeter. Default is 0.01.
    - display (bool): If True, displays the image with the outline. Default is False.

    Returns:
    - polygon (list of tuples): List of (x, y) coordinates representing the outer outline.
                                 Returns None if no contour is found or an error occurs.
    """

    try:
        # Read the image
        img = cv2.imread(image_path)
        
        if img is None:
            print(f"Error: Unable to load image at '{image_path}'.")
            return None
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Threshold the image to binary (invert if necessary)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
        # Apply morphological closing to close small gaps
        kernel = np.ones((kernel_size, kernel_size), np.uint8)
        closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            print("No contours found in the image.")
            return None
        
        # Select the largest contour assuming it's the outer outline
        max_contour = max(contours, key=cv2.contourArea)
        
        # Approximate the contour to reduce the number of points
        epsilon = epsilon_ratio * cv2.arcLength(max_contour, True)
        approx = cv2.approxPolyDP(max_contour, epsilon, True)
        
        # Extract (x, y) coordinates
        polygon = [(point[0][0], point[0][1]) for point in approx]
        
        if display:
            # Draw the outline on the original image
            outlined_image = img.copy()
            cv2.drawContours(outlined_image, [approx], -1, (0, 255, 0), 2)  # Green outline
            
            # Display the image
            cv2.imshow('Floor Plan with Outer Outline', outlined_image)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        
        return polygon
    
    except Exception as e:
        print(f"An error occurred: {e}")
        return None
