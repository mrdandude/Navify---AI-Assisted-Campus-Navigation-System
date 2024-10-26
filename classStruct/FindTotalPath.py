from TreeNode import TreeNode
from LocalAStar import LocalAStar
from database import Database

class FindTotalPath:
    def __init__(self, database):
        self.root = TreeNode()
        self.database = database
    
    def is_same_building(self, start_node, goal_node):
        return start_node.building_id == goal_node.building_id
    
    def create_tree(self, start_node, goal_node):
        # If same building find the shortest path
        if self.is_same_building(start_node, goal_node):
            node_list, edge_list = self.database.get_building_graph(start_node.building_id)
            algorithm = LocalAStar(start_node, goal_node, node_list, edge_list)
            time, path = algorithm.find_path()
            new_node = TreeNode(self.root, time, path)
            self.root.add_child(new_node)
            return
        
        # If the start node is indoor we find all paths to entrances
        if start_node.building_id != "Outdoor":
            node_list, edge_list = self.database.get_building_graph(start_node.building_id)
            entrance_list, _ = self.database.get_building_entrances(start_node.building_id)
            for entrance in entrance_list:
                algorithm = LocalAStar(start_node, entrance, node_list, edge_list)
                time, path = algorithm.find_path()
                new_node = TreeNode(self.root, time, path)
                self.root.add_child(new_node)

            # Get paths from all the children
            node_list, edge_list = self.database.get_building_graph("Outdoor")
            for child in self.root.get_children():
                # If the goal node is outdoor we find the paths and finish      
                if goal_node.building_id == "Outdoor":         
                    start_node = child.get_last_path_node()
                    start_node = self.database.get_corresponding_entrance(start_node)
                    algorithm = LocalAStar(start_node, goal_node, node_list, edge_list)
                    time, path = algorithm.find_path()
                    new_node = TreeNode(child, child.get_time_to_reach_node()+time, child.get_path_to_reach_node()+path)
                    child.add_child(new_node)
                    return
                
                # Else if the goal node is indoor we find all the paths to the entrance
                _, entrance_list = self.database.get_building_entrances(goal_node.building_id)
                for baby_entrance in entrance_list:
                    start_node = child.get_last_path_node()
                    algorithm = LocalAStar(start_node, baby_entrance, node_list, edge_list)
                    time, path = algorithm.find_path()
                    new_node = TreeNode(child, child.get_time_to_reach_node() + time, child.get_path_to_reach_node() + path)
                    child.add_child(new_node)

                    # Calculate from entrance to inside building
                    start_node = new_node.get_last_path_node()
                    start_node = self.database.get_corresponding_entrance(start_node)
                    node_list, edge_list = self.database.get_building_graph(goal_node.building_id)
                    algorithm = LocalAStar(start_node, goal_node, node_list, edge_list)
                    time, path = algorithm.find_path()
                    newest_node = TreeNode(new_node, new_node.get_time_to_reach_node()+time, new_node.get_path_to_reach_node()+path )
                    new_node.add_child(newest_node)


    def get_path(self):
        leaf_nodes = self.get_leaf_nodes(self.root)
        shortest_path_node = min(leaf_nodes, key=lambda node: node.time_to_reach_node)
        return shortest_path_node.time_to_reach_node, shortest_path_node.path_to_reach_node

    def get_leaf_nodes(self, node):
        if not node.get_children():
            return [node]
        else:
            leaf_nodes = []
            for child in node.get_children():
                leaf_nodes.extend(self.get_leaf_nodes(child))
            return leaf_nodes



