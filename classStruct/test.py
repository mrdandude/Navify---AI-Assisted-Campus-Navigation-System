from FindTotalPath import FindTotalPath
from Node import Node
from Edge import Edge
from database import Database

node1 = Node(0, 0, False, "MU")
node3 = Node(1, 1, False, "MU") 
node2 = Node(0, 1, False, "MU") # Local coordinates
node4 = Node(0, 0, True, "Building") # Global coordinates
node5 = Node(1, 1, True, "Outdoor")
node6 = Node(0, 1, True, "Outdoor")
edge1 = Edge(node1, node2, 3)
edge2 = Edge(node1, node3, 9)
edge3 = Edge(node2, node3, 5)
edge4 = Edge(node4, node6, 10)
edge5 = Edge(node5, node6, 1)

node_dict = {"MU": [node1, node2, node3], 
              "Outdoor": [node4, node5, node6]}

edge_dict = {"MU": [edge1, edge2, edge3], 
              "Outdoor": [edge4, edge5]}

indoor_entrance_dict = {"MU": [node2]}

outdoor_entrance_dict = {"MU": [node4]}

data = Database(node_dict, edge_dict, indoor_entrance_dict, outdoor_entrance_dict)
algorithm = FindTotalPath(data)

algorithm.create_tree(node1, node6)
print(algorithm.get_path())


