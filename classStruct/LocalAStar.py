
import heapq

class LocalAStar:
    def __init__(self):
        self.open_set = []
        self.counter = 0  # Counter for unique heap entries
        self.closed_set = set()
        self.came_from = {}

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

    def find_path(self, start_node, goal_node, nodes, edges):
        # Initialize the open set with the start node
        self.open_set = []
        self.counter = 0
        heapq.heappush(self.open_set, (start_node.f_score, self.counter, start_node))

        # Clear closed set and came_from dict from any previous runs
        self.closed_set = set()
        self.came_from = {}

        # Initialize g_scores and f_scores for all nodes
        for node in nodes:
            node.g_score = float('inf')
            node.f_score = float('inf')

        # Set the g_score and f_score for the start node
        start_node.g_score = 0.0
        start_node.update_cost(goal_node.x, goal_node.y)

        while self.open_set:
            current_f_score, _, current_node = heapq.heappop(self.open_set)

            if current_node in self.closed_set:
                continue

            if current_node == goal_node:
                path = self._reconstruct_path(current_node)
                total_cost = goal_node.g_score
                return total_cost, path

            self.closed_set.add(current_node)

            for neighbor, edge in self._get_neighbors(current_node, edges):
                if neighbor in self.closed_set:
                    continue

                tentative_g_score = current_node.g_score + edge.get_weight()

                if tentative_g_score < neighbor.g_score:
                    self.came_from[neighbor] = current_node
                    neighbor.g_score = tentative_g_score
                    neighbor.update_cost(goal_node.x, goal_node.y)

                    self.counter += 1
                    heapq.heappush(self.open_set, (neighbor.f_score, self.counter, neighbor))
                    
        return None, None
