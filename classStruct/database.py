# Database class stores a dictionary of nodes, edges and the nodes in the entrances
class Database:
    def __init__(self, node_dict, edge_dict, indoor_entrance_dict, outdoor_entrance_dict):
        self.node_dict = node_dict
        self.edge_dict = edge_dict
        self.indoor_entrance_dict = indoor_entrance_dict
        self.outdoor_entrance_dict = outdoor_entrance_dict
        

    # Returns nodes and edges for a specific building
    def get_building_graph(self, building_id):
        return self.node_dict[building_id], self.edge_dict[building_id]
    
    # Returns indoor and outdoor entrances
    def get_building_entrances(self, building_id):
        return self.indoor_entrance_dict[building_id], self.outdoor_entrance_dict[building_id]
    
    # Get the indoor entrance node from outdoor and vice versa
    def get_corresponding_entrance(self, node):
        # If it is an indoor node return the outdoor one and vice verse
        if self.is_entrance(node) == False:
            return node
        if node in self.indoor_entrance_dict[node.building_id]: 
            return self.outdoor_entrance_dict[node.building_id][self.indoor_entrance_dict[node.building_id].index(node)]
        elif node in self.outdoor_entrance_dict[node.building_id]:
            return self.indoor_entrance_dict[node.building_id][self.outdoor_entrance_dict[node.building_id].index(node)]
        else:
            return node

    def is_entrance(self, node):    
        if node.building_id not in self.indoor_entrance_dict:
            return False
        if (node in self.indoor_entrance_dict[node.building_id]) or (node in self.outdoor_entrance_dict[node.building_id]):   
            return True
        else: 
            return False

    
