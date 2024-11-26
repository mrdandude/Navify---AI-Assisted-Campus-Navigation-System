import numpy as np
from collections import deque
import matplotlib.pyplot as plt
import time

def read_binary_image(image_path):
    """
    Reads a binary image and converts it to a numpy array.
    """
    from PIL import Image
    img = Image.open(image_path).convert('L')
    binary_img = np.array(img) > 128
    return binary_img.astype(np.uint8)

def bfs_shortest_path(binary_img, start, end):
    """
    Performs BFS to find the shortest path in a binary image.

    Parameters:
    - binary_img (numpy.ndarray): Binary image (1 for walkable, 0 for obstacles).
    - start (tuple): Start position (row, col).
    - end (tuple): End position (row, col).

    Returns:
    - list: The shortest path as a list of (row, col) tuples, or an empty list if no path exists.
    """
    rows, cols = binary_img.shape
    queue = deque([start])
    visited = set()
    visited.add(start)
    parent = {}

    while queue:
        current = queue.popleft()

        if current == end:
            # Path found
            return reconstruct_path(parent, start, end)

        row, col = current
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
            nr, nc = row + dr, col + dc
            neighbor = (nr, nc)

            if (
                0 <= nr < rows and 0 <= nc < cols and
                neighbor not in visited and binary_img[nr, nc] == 1
            ):
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    # No path found
    return []

def reconstruct_path(parent, start, end):
    """
    Reconstructs the shortest path from the start to the end using the parent dictionary.
    """
    path = []
    node = end
    while node != start:
        path.append(node)
        node = parent[node]
    path.append(start)
    path.reverse()
    return path

def main():
    # Load binary image
    image_path = "Code/CutImages/Memorial Union.png"  # Replace with your image path
    binary_img = read_binary_image(image_path)

    # Define start and end points
    start = (1900,200)  # Replace with your start point
    end = (400,2000)  # Replace with your end point

    print("Performing BFS...")
    start_time = time.time()
    path = bfs_shortest_path(binary_img, start, end)
    end_time = time.time()

    if path:
        print(f"Path found with length {len(path)}.")
    else:
        print("No path found.")

    print(f"Pathfinding completed in {end_time - start_time:.4f} seconds.")

    # Plot result
    plt.imshow(binary_img, cmap='gray')
    if path:
        path_rows, path_cols = zip(*path)
        plt.plot(path_cols, path_rows, color='red', linewidth=2, label='Path')
    plt.scatter([start[1], end[1]], [start[0], end[0]], color='blue', s=100, label='Start/End')
    plt.title("Shortest Path Found with BFS")
    plt.legend()
    plt.show()

if __name__ == "__main__":
    main()
