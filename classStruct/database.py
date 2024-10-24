from Node import Node
from Edge import Edge
from LocalAStar import LocalAStar  

node1 = Node(0, 0, False, False, "MU")
node3 = Node(1, 1, False, False, "MU") 

node2 = Node(0, 1, False, True, "MU") # Local coordinates
node4 = Node(0, 0, True, False, "Building") # Global coordinates

node5 = Node(1, 1, True, False, "Outdoor")
node6 = Node(0, 1, True, False, "Outdoor")
edge1 = Edge(node1, node2, 3)
edge2 = Edge(node1, node3, 9)
edge3 = Edge(node2, node3, 5)
edge4 = Edge(node2, node4, 0)
edge5 = Edge(node4, node6, 10)
edge6 = Edge(node5, node6, 1)


node_dict = [{"MU": [node1, node2, node3], 
              "Outdoor": [node4, node5, node6]}]

edge_dict = {"MU": [edge1, edge2, edge3], 
              "Outdoor": [edge5, edge6]}

indoor_entrance_dict = [{"MU": [node2]}]

outdoor_entrance_dict = [{"MU": [node4]}]