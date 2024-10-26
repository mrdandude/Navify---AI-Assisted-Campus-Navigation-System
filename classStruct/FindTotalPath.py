from TreeNode import TreeNode
from LocalAStar import LocalAStar
from database import Database

class FindTotalPath:
    def __init__(self, database):
        self.root = TreeNode()
        self.database = database
        self.algorithm = LocalAStar()

    def find_and_add_path(self, start, goal, building_id, parent_node):
        node_list, edge_list = self.database.get_building_graph(building_id)
        time, path = self.algorithm.find_path(start, goal, node_list, edge_list)
        parent_node.add_child(time, path)
        return path

    def create_tree(self, start_node, goal_node):
        if self.is_same_building(start_node, goal_node):
            self.find_and_add_path(start_node, goal_node, start_node.building_id, self.root)
            return

        if start_node.building_id != "Outdoor":
            self.add_paths_to_building_entrances(start_node)

        for child in self.root.get_children():
            start_node = (
                self.database.get_corresponding_entrance(child.get_last_path_node())
                if goal_node.building_id == "Outdoor"
                else child.get_last_path_node()
            )
            self.find_and_add_path(start_node, goal_node, "Outdoor", child)

            if goal_node.building_id != "Outdoor":
                self.connect_to_goal_building(child, goal_node)

    def add_paths_to_building_entrances(self, start_node):
        entrances, _ = self.database.get_building_entrances(start_node.building_id)
        for entrance in entrances:
            self.find_and_add_path(start_node, entrance, start_node.building_id, self.root)

    def connect_to_goal_building(self, child, goal_node):
        entrances, _ = self.database.get_building_entrances(goal_node.building_id)
        for entrance in entrances:
            last_outdoor_node = child.get_last_path_node()
            indoor_start = self.database.get_corresponding_entrance(last_outdoor_node)
            self.find_and_add_path(indoor_start, goal_node, goal_node.building_id, child.get_children()[0])

    def is_same_building(self, start_node, goal_node):
        return start_node.building_id == goal_node.building_id

    def get_path(self):
        leaf_nodes = self.get_leaf_nodes(self.root)
        shortest_path_node = min(leaf_nodes, key=lambda node: node.time_to_reach_node)
        return shortest_path_node.time_to_reach_node, shortest_path_node.path_to_reach_node

    def get_leaf_nodes(self, node):
        if not node.get_children():
            return [node]
        return [leaf for child in node.get_children() for leaf in self.get_leaf_nodes(child)]
