import math
import heapq

R = 6371.0  # Radius of the Earth in kilometers

class AStar:
    def __init__(self):
        self.open_set = []
        self.counter = 0  # Counter for unique heap entries
        self.closed_set = set()
        self.came_from = {}
        self.g_scores = {}  # Dictionary to store g-scores for each node
        self.f_scores = {}  # Dictionary to store f-scores for each node

    def _get_neighbors(self, node, edges):
        neighbors = []
        for edge in edges:
            if edge.node1 == node:
                neighbors.append((edge.node2, edge))
            elif edge.node2 == node:
                neighbors.append((edge.node1, edge))
        return neighbors

    def _reconstruct_path(self, current_node):
        path = [current_node]
        while current_node in self.came_from:
            current_node = self.came_from[current_node]
            path.append(current_node)
        path.reverse()
        return path

    def heuristic(self, node, goal_node):
        # If using local coordinates, use Euclidean distances
        if not node.use_global_coords:
            return math.sqrt((node.x - goal_node.x) ** 2 + (node.y - goal_node.y) ** 2)
        
        return math.sqrt((node.x - goal_node.x) ** 2 + (node.y - goal_node.y) ** 2)
        # Else if using global coordinates, calculate distance using the Haversine formula (Just comment above line)
        lon1_rad = math.radians(node.x)
        lat1_rad = math.radians(node.y)
        lon2_rad = math.radians(goal_node.x)
        lat2_rad = math.radians(goal_node.y)

        delta_lon = lon2_rad - lon1_rad
        delta_lat = lat2_rad - lat1_rad

        a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
        return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))

    def update_cost(self, node, goal_node):
        # Update f_score using g_score and heuristic
        self.f_scores[node] = self.g_scores[node] + self.heuristic(node, goal_node)

    def find_path(self, start_node, goal_node, nodes, edges):
        # Initialize the open set with the start node
        self.open_set = []
        self.counter = 0
        heapq.heappush(self.open_set, (0, self.counter, start_node))

        # Clear previous runs' data
        self.closed_set = set()
        self.came_from = {}
        self.g_scores = {node: float('inf') for node in nodes}
        self.f_scores = {node: float('inf') for node in nodes}

        # Set g_score and f_score for the start node
        self.g_scores[start_node] = 0.0
        self.update_cost(start_node, goal_node)

        while self.open_set:
            current_f_score, _, current_node = heapq.heappop(self.open_set)

            if current_node in self.closed_set:
                continue

            if current_node == goal_node:
                path = self._reconstruct_path(current_node)
                total_cost = self.g_scores[goal_node]
                return total_cost, path

            self.closed_set.add(current_node)

            for neighbor, edge in self._get_neighbors(current_node, edges):
                if neighbor in self.closed_set:
                    continue

                tentative_g_score = self.g_scores[current_node] + edge.get_weight()

                if tentative_g_score < self.g_scores[neighbor]:
                    self.came_from[neighbor] = current_node
                    self.g_scores[neighbor] = tentative_g_score
                    self.update_cost(neighbor, goal_node)

                    if neighbor not in [n[2] for n in self.open_set]:
                        self.counter += 1
                        heapq.heappush(self.open_set, (self.f_scores[neighbor], self.counter, neighbor))

        return None, None
