import TreeNode
import LocalAStar
from database import node_dict
from database import edge_dict
from database import indoor_entrance_dict
from database import outdoor_entrance_dict

class FindTotalPath:
    def __init__(self):
        self.root = TreeNode()
    
    def is_same_building(self, start_node, goal_node):
        return start_node.building_id == goal_node.building_id
    
    def find_path(self, start_node, goal_node):
        if self.is_same_building(start_node, goal_node):
            node_list = node_dict[start_node.building_id]
            edge_list = node_dict[start_node.building_id]
            algorithm = LocalAStar(start_node, goal_node, node_list, edge_list)
            time, path = algorithm.find_path()
            return
        
        if start_node.building_id != "Outdoor":
            node_list = node_dict[start_node.building_id]
            edge_list = node_dict[start_node.building_id]
            entrance_list = node_dict[start_node.building_id]
            for entrance in entrance_list:
                algorithm = LocalAStar(start_node, entrance, node_list, edge_list)
                time, path = algorithm.find_path()
                new_node = TreeNode(self.root, time, path)
                self.root.add_child(new_node)

            for child in self.root.get_children():
                if goal_node.building_id == "Outdoor":
                    start_node = child.get_path_to_reach_node()[-1]
                    algorithm = LocalAStar(start_node, goal_node, node_list, edge_list)
                    time, path = algorithm.find_path()
                    new_node = TreeNode(child, time, path)
                    child.add_child(new_node)
         

    def select_paths(self):
        leaf_nodes = self.get_leaf_nodes(self.root)
        shortest_path_node = min(leaf_nodes, key=lambda node: node.time_to_reach_node)
        shortest_path = shortest_path_node.get(shortest_path_node)
        return shortest_path

    def get_leaf_nodes(self, node):
        if not node.get_children():
            return [node]
        else:
            leaf_nodes = []
            for child in node.get_children():
                leaf_nodes.extend(self.get_leaf_nodes(child))
            return leaf_nodes



