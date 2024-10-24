import heapq

class LocalAStar:
    def __init__(self, start_node, goal_node, nodes, edges):
        self.start_node = start_node
        self.goal_node = goal_node
        self.nodes = nodes
        self.edges = edges

        # Initialize the open set as a priority queue (heap)
        self.open_set = []
        self.counter = 0  # Counter for unique heap entries
        heapq.heappush(self.open_set, (self.start_node.f_score, self.counter, self.start_node))

        # Closed set to keep track of visited nodes
        self.closed_set = set()

        # For reconstructing the path
        self.came_from = {}

        # Initialize g_scores and f_scores for all nodes
        for node in self.nodes:
            node.g_score = float('inf')
            node.f_score = float('inf')

        # Set the g_score and f_score for the start node
        self.start_node.g_score = 0.0
        self.start_node.update_cost(self.goal_node.x, self.goal_node.y)

    def _get_neighbors(self, node):
        neighbors = []
        for edge in self.edges:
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

    def find_path(self):
        while self.open_set:
            current_f_score, _, current_node = heapq.heappop(self.open_set)

            if current_node in self.closed_set:
                continue

            if current_node == self.goal_node:
                path = self._reconstruct_path(current_node)
                total_cost = self.goal_node.g_score
                return total_cost, path

            self.closed_set.add(current_node)

            for neighbor, edge in self._get_neighbors(current_node):
                if neighbor in self.closed_set:
                    continue

                tentative_g_score = current_node.g_score + edge.get_weight()

                if tentative_g_score < neighbor.g_score:
                    self.came_from[neighbor] = current_node
                    neighbor.g_score = tentative_g_score
                    neighbor.update_cost(self.goal_node.x, self.goal_node.y)

                    self.counter += 1
                    heapq.heappush(self.open_set, (neighbor.f_score, self.counter, neighbor))
        return None, None