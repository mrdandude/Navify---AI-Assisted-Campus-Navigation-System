from Node import Node 

class Edge: 
    def __init__(self, node1: Node, node2: Node, baseline_weight: float ):
        self.node1 = node1
        self.node2 = node2
        self.weight = baseline_weight
        self.baseline_weight = baseline_weight
        
    def __str__(self):
        return f"Edge between {self.node1} and {self.node2} with weight {self.weight} and baseline weight {self.baseline_weight}"  

    def get_nodes(self):
        return (self.node1, self.node2)

    def get_weight(self):
        return self.weight

    def get_baseline_weight(self):
        return self.baseline_weight

    def set_weight(self, new_weight: float):
        self.weight = new_weight

    def set_baseline_weight(self, new_baseline_weight: float):
        self.baseline_weight = new_baseline_weight

     