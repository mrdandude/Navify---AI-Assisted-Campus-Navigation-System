import xml.etree.ElementTree as ET
import numpy as np
import matplotlib.pyplot as plt
import cv2
from scipy.interpolate import interp1d

def find_floor_plan_outline(image_path, 
                            kernel_size=5, 
                            epsilon_ratio=0.01, 
                            display=False):
    """
    Finds the outer outline of a floor plan image and returns it as a closed polygon.

    Parameters:
    - image_path (str): Path to the input floor plan PNG image.
    - kernel_size (int): Size of the kernel for morphological operations. Default is 5.
    - epsilon_ratio (float): Approximation accuracy as a ratio of the contour perimeter. Default is 0.01.
    - display (bool): If True, displays the image with the outline. Default is False.

    Returns:
    - polygon (list of tuples): List of (x, y) coordinates representing the closed outer outline.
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
        
        # Ensure the polygon is closed
        if polygon[0] != polygon[-1]:
            polygon.append(polygon[0])
        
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

def parse_osm_buildings(buildings_osm_file_path, nodes_osm_file_path):
    """
    Parses building polygons and entrances from OSM files.

    :param buildings_osm_file_path: Path to the OSM file containing buildings (ways and relations).
    :param nodes_osm_file_path: Path to the OSM file containing nodes.
    :return: Dictionary of buildings with their polygons and entrances.
    """
    # Dictionaries to hold the parsed data
    nodes = {}      # node_id -> {'coords': (lon, lat), 'tags': {tag_key: tag_value}}
    ways = {}       # way_id -> {'nodes': [node_ids], 'tags': {tag_key: tag_value}}
    # relations parsing can be added here if needed

    # First, parse the nodes OSM file to collect nodes
    tree_nodes = ET.parse(nodes_osm_file_path)
    root_nodes = tree_nodes.getroot()

    # Collect all nodes from the nodes file
    for element in root_nodes.findall('node'):
        node_id = element.attrib['id']
        lat = float(element.attrib['lat'])
        lon = float(element.attrib['lon'])
        tags = {}
        for child in element:
            if child.tag == 'tag':
                tags[child.attrib['k']] = child.attrib['v']
        nodes[node_id] = {'coords': (lon, lat), 'tags': tags}

    # Now parse the buildings OSM file
    tree_buildings = ET.parse(buildings_osm_file_path)
    root_buildings = tree_buildings.getroot()

    # Collect any nodes in the buildings file (in case there are additional nodes)
    for element in root_buildings.findall('node'):
        node_id = element.attrib['id']
        lat = float(element.attrib['lat'])
        lon = float(element.attrib['lon'])
        tags = {}
        for child in element:
            if child.tag == 'tag':
                tags[child.attrib['k']] = child.attrib['v']
        nodes[node_id] = {'coords': (lon, lat), 'tags': tags}

    # Collect all ways
    for element in root_buildings.findall('way'):
        way_id = element.attrib['id']
        nds = []
        tags = {}
        for child in element:
            if child.tag == 'nd':
                nds.append(child.attrib['ref'])
            elif child.tag == 'tag':
                tags[child.attrib['k']] = child.attrib['v']
        ways[way_id] = {'nodes': nds, 'tags': tags}

    # Initialize the buildings dictionary
    buildings = {}  # building_id_or_name -> {'polygons': [list of polygons], 'entrances': [list of (lon, lat)]}

    # Process ways that are buildings
    for way_id, way_data in ways.items():
        tags = way_data['tags']
        if 'building' in tags:
            building_id = tags.get('name', way_id)
            node_ids = way_data['nodes']
            polygon = []
            entrances = []
            missing_nodes = []
            for node_id in node_ids:
                if node_id in nodes:
                    node = nodes[node_id]
                    lon_lat = node['coords']
                    polygon.append(lon_lat)
                    if 'entrance' in node['tags']:
                        entrances.append(lon_lat)
                else:
                    missing_nodes.append(node_id)
            if missing_nodes:
                print(f"Warning: Nodes {missing_nodes} are missing for building '{building_id}'.")
            building_info = {'polygons': [polygon], 'entrances': entrances}
            if building_id in buildings:
                # Append to existing building data
                buildings[building_id]['polygons'].append(polygon)
                buildings[building_id]['entrances'].extend(entrances)
            else:
                buildings[building_id] = building_info

    return buildings

def interpolate_polygon(P, num_points):
    """
    Interpolates a polygon to have a specified number of points.

    :param P: N x 2 array of polygon coordinates
    :param num_points: Desired number of points
    :return: num_points x 2 array of interpolated coordinates
    """
    # Compute cumulative distances along the polygon
    distances = np.sqrt(((np.diff(P, axis=0)) ** 2).sum(axis=1))
    cumulative_distances = np.insert(np.cumsum(distances), 0, 0)

    # Normalize cumulative distances to [0, 1]
    cumulative_distances /= cumulative_distances[-1]

    # Handle closed polygons by ensuring the first and last points are the same
    if not np.array_equal(P[0], P[-1]):
        P = np.vstack([P, P[0]])
        distances = np.sqrt(((np.diff(P, axis=0)) ** 2).sum(axis=1))
        cumulative_distances = np.insert(np.cumsum(distances), 0, 0)
        cumulative_distances /= cumulative_distances[-1]

    # Create interpolators
    interp_func_x = interp1d(cumulative_distances, P[:, 0], kind='linear')
    interp_func_y = interp1d(cumulative_distances, P[:, 1], kind='linear')

    # Generate new points
    new_distances = np.linspace(0, 1, num_points, endpoint=False)
    P_interp = np.vstack((interp_func_x(new_distances), interp_func_y(new_distances))).T

    return P_interp

def compute_optimal_rotation_scale(P_global, P_local):
    """
    Computes the optimal rotation matrix and scale factor that minimizes
    the difference between P_global and P_local.

    :param P_global: N x 2 array of global coordinates (centered)
    :param P_local: N x 2 array of local coordinates (centered)
    :return: scale s, rotation matrix R
    """
    # Compute covariance matrix
    C = P_global.T @ P_local
    # Singular Value Decomposition
    U, D, Vt = np.linalg.svd(C)
    # Compute rotation
    R = Vt.T @ U.T
    # Handle reflection case
    if np.linalg.det(R) < 0:
        Vt[-1, :] *= -1
        R = Vt.T @ U.T
    # Compute scale
    s = np.sum(D) / np.sum(P_global ** 2)
    return s, R

def compute_similarity_transform_different_points(P_global, P_local):
    """
    Computes the best similarity transformation (scale, rotation, translation)
    that maps P_global to P_local even if they have different numbers of points.

    :param P_global: N x 2 array of global coordinates (lon, lat)
    :param P_local: M x 2 array of local coordinates (x, y)
    :return: scale s, rotation matrix R, translation vector t
    """
    # Compute centroids
    centroid_global = P_global.mean(axis=0)
    centroid_local = P_local.mean(axis=0)

    # Center the polygons
    P_global_centered = P_global - centroid_global
    P_local_centered = P_local - centroid_local

    # Interpolate the polygons to have the same number of points
    num_points = max(len(P_global_centered), len(P_local_centered))
    P_global_interp = interpolate_polygon(P_global_centered, num_points)
    P_local_interp = interpolate_polygon(P_local_centered, num_points)

    # Compute the optimal rotation and scale
    s, R = compute_optimal_rotation_scale(P_global_interp, P_local_interp)

    # Compute translation
    t = centroid_local - s * (R @ centroid_global)

    return s, R, t

def transform_points(X, s, R, t):
    """
    Applies the similarity transformation to points X.

    :param X: N x 2 array of points to transform
    :param s: Scale factor
    :param R: 2 x 2 rotation matrix
    :param t: 2-element translation vector
    :return: Transformed points Y
    """
    Y = s * (R @ X.T).T + t
    return Y

from pyproj import Transformer

def project_coordinates(lon_lat_array):
    """
    Projects an array of (lon, lat) coordinates to (x, y) using a local projection.

    :param lon_lat_array: N x 2 array of (lon, lat)
    :return: N x 2 array of (x, y)
    """
    # Compute the centroid
    centroid_lon = lon_lat_array[:, 0].mean()
    centroid_lat = lon_lat_array[:, 1].mean()

    # Create a local projection centered at the centroid
    transformer = Transformer.from_crs(
        "epsg:4326",
        f"+proj=tmerc +lat_0={centroid_lat} +lon_0={centroid_lon} "
        "+k=1 +x_0=0 +y_0=0 +datum=WGS84",
        always_xy=True
    )

    # Project the coordinates
    x, y = transformer.transform(lon_lat_array[:, 0], lon_lat_array[:, 1])
    xy_array = np.column_stack((x, y))
    return xy_array

def map_entrances_to_local(polygon_local, polygon_global, entrances_global):
    """
    Maps global entrance points to local coordinates by projecting and transforming.

    :param polygon_local: List of (x, y) tuples in local coordinates
    :param polygon_global: List of (lon, lat) tuples in global coordinates
    :param entrances_global: List of (lon, lat) tuples of entrance points in global coordinates
    :return: List of (x, y) tuples of entrance points in local coordinates
    """
    # Convert lists to numpy arrays
    P_global = np.array(polygon_global)
    P_local = np.array(polygon_local)
    E_global = np.array(entrances_global)

    # Project the global coordinates to x, y in meters
    all_lon_lat = np.vstack((P_global, E_global))
    projected_coords = project_coordinates(all_lon_lat)
    P_global_projected = projected_coords[:len(P_global)]
    E_global_projected = projected_coords[len(P_global):]

    # Optionally flip the y-axis of the local polygon to match coordinate systems
    # Verify if this is necessary after projection
    # P_local[:, 1] = -P_local[:, 1]

    # Compute the similarity transformation
    s, R, t = compute_similarity_transform_different_points(P_global_projected, P_local)
    # After computing s, R, t


    # Apply the transformation to E_global_projected
    E_local = transform_points(E_global_projected, s, R, t)

    

    # Optionally flip back the y-axis of the local entrances
    # E_local[:, 1] = -E_local[:, 1]

    return E_local.tolist()


def plot_polygons_and_entrances(polygon_global, polygon_local, entrances_global, entrances_local, floor_plan_image, title=''):
    """
    Plots and compares the global and local polygons along with entrances.

    :param polygon_global: List of (lon, lat) tuples in global coordinates
    :param polygon_local: List of (x, y) tuples in local coordinates
    :param entrances_global: List of (lon, lat) tuples in global coordinates
    :param entrances_local: List of (x, y) tuples in local coordinates
    :param floor_plan_image: Path to the floor plan image
    :param title: Title of the plot
    """
    plt.figure(figsize=(12, 6))

    # Plot Global Polygon and Entrances
    plt.subplot(1, 2, 1)
    polygon_global_np = np.array(polygon_global)
    plt.plot(polygon_global_np[:, 0], polygon_global_np[:, 1], 'b-', label='Global Polygon (OSM)')
    if entrances_global:
        entrances_global_np = np.array(entrances_global)
        plt.plot(entrances_global_np[:, 0], entrances_global_np[:, 1], 'ro', label='Global Entrances')
    plt.title('Global Coordinates')
    plt.xlabel('Longitude')
    plt.ylabel('Latitude')
    plt.legend()
    plt.axis('equal')
    plt.grid(True)

    # Plot Local Polygon and Entrances
    plt.subplot(1, 2, 2)
    polygon_local_np = np.array(polygon_local)
    
    # Display the floor plan image as background
    img = cv2.imread(floor_plan_image)
    if img is not None:
        # Convert BGR to RGB for matplotlib
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        height, width, _ = img_rgb.shape
        plt.imshow(img_rgb, extent=(0, width, height, 0), origin='upper')  # origin='upper'
    else:
        print(f"Warning: Unable to load image at '{floor_plan_image}'. Proceeding without background.")

    # Plot the local polygon
    plt.plot(polygon_local_np[:, 0], polygon_local_np[:, 1], 'g-', label='Local Polygon (Floor Plan)')
    if entrances_local:
        entrances_local_np = np.array(entrances_local)
        plt.plot(entrances_local_np[:, 0], entrances_local_np[:, 1], 'mo', label='Local Entrances')
    plt.title('Local Coordinates')
    plt.xlabel('X (pixels)')
    plt.ylabel('Y (pixels)')
    plt.legend()
    plt.axis('equal')
    plt.grid(True)

    plt.suptitle(title)
    plt.tight_layout()
    plt.show()

def plot_alignment(polygon_global, polygon_local_transformed, entrances_global, entrances_local_transformed, title=''):
    """
    Plots the alignment between global and transformed local polygons with entrances.

    :param polygon_global: List of (lon, lat) tuples in global coordinates
    :param polygon_local_transformed: List of (x, y) tuples in local coordinates transformed to global
    :param entrances_global: List of (lon, lat) tuples in global coordinates
    :param entrances_local_transformed: List of (x, y) tuples in local coordinates transformed to global
    :param title: Title of the plot
    """
    plt.figure(figsize=(8, 8))
    polygon_global_np = np.array(polygon_global)
    polygon_local_transformed_np = np.array(polygon_local_transformed)

    # Plot Global Polygon
    plt.plot(polygon_global_np[:, 0], polygon_global_np[:, 1], 'b-', label='Global Polygon (OSM)')
    # Plot Transformed Local Polygon
    plt.plot(polygon_local_transformed_np[:, 0], polygon_local_transformed_np[:, 1], 'g--', label='Local Polygon Transformed')

    # Plot Entrances
    if entrances_global:
        entrances_global_np = np.array(entrances_global)
        plt.plot(entrances_global_np[:, 0], entrances_global_np[:, 1], 'ro', label='Global Entrances')
    if entrances_local_transformed:
        entrances_local_transformed_np = np.array(entrances_local_transformed)
        plt.plot(entrances_local_transformed_np[:, 0], entrances_local_transformed_np[:, 1], 'mo', label='Local Entrances Transformed')

    plt.title(title)
    plt.xlabel('Longitude / X')
    plt.ylabel('Latitude / Y')
    plt.legend()
    plt.axis('equal')
    plt.grid(True)
    plt.show()

# Example usage
if __name__ == "__main__":
    # Paths to your OSM files
    buildings_osm_file = 'data/buildings.osm'  # Update with your actual file path
    nodes_osm_file = 'data/nodes.osm'          # Update with your actual file path
    
    # Path to your floor plan image
    floor_plan_image = 'CroppedImages/WalkerHallFirstFloor.png'  # Update with your actual image path
    
    # Parse the buildings
    buildings = parse_osm_buildings(buildings_osm_file, nodes_osm_file)
    
    # Specify the building you want to work with
    building_name = 'Walker Hall'  # Replace with your building's name as in OSM
    building_data = buildings.get(building_name)
    
    if building_data:
        # Get the building polygon in global coordinates (OSM)
        polygon_global = building_data['polygons'][0]  # Assuming one polygon
        # Get the entrance points in global coordinates
        entrances_global = building_data['entrances']
        
        # Extract the floor plan polygon in local coordinates using OpenCV
        polygon_local = find_floor_plan_outline(floor_plan_image, 
                                                kernel_size=100, 
                                                epsilon_ratio=0.01, 
                                                display=False)
        
        if polygon_local is None:
            print("Failed to extract the floor plan outline.")
        else:
            # Ensure the local polygon is closed
            if polygon_local[0] != polygon_local[-1]:
                polygon_local.append(polygon_local[0])
            
            # Map the entrance points to local coordinates
            entrances_local = map_entrances_to_local(polygon_local, polygon_global, entrances_global)
            print("Entrances in Local Coordinates:")
            for idx, entrance in enumerate(entrances_local, 1):
                print(f"Entrance {idx}: {entrance}")
            
            # Plot and compare the original polygons and mapped entrances
            plot_polygons_and_entrances(polygon_global, polygon_local, entrances_global, entrances_local, floor_plan_image,
                                        title=f"Building: {building_name} - Global vs Local Coordinates")
            
            # To visualize the alignment, transform the local polygon to global coordinates
            # and plot both together
            # Convert lists to numpy arrays
            polygon_local_np = np.array(polygon_local)
            polygon_global_np = np.array(polygon_global)
            entrances_local_np = np.array(entrances_local)
            
            # Flip the y-axis of the local polygon and entrances to match coordinate systems
            polygon_local_np[:, 1] = -polygon_local_np[:, 1]
            entrances_local_np[:, 1] = -entrances_local_np[:, 1]

            # Compute the similarity transform
            s, R, t = compute_similarity_transform_different_points(polygon_global_np, polygon_local_np)
            
            # Transform the local polygon to global coordinates
            polygon_local_transformed = transform_points(polygon_local_np, s, R, t)
            # Transform the local entrances to global coordinates
            entrances_local_transformed = transform_points(entrances_local_np, s, R, t)
            
            # Plot the alignment
            plot_alignment(polygon_global, polygon_local_transformed, entrances_global, entrances_local_transformed,
                          title=f"Alignment: {building_name} - Global vs Transformed Local Coordinates")
    
    else:
        print(f"Building '{building_name}' not found in the OSM data.")
