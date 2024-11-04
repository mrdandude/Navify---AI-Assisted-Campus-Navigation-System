from Code.code.Pathfinding.global_pathfinder import TotalPathfinder
from Code.code.Pathfinding.graph import Node, Edge
from Code.code.Pathfinding.database import Database
from Code.code.Pathfinding.local_pathfinder import AStar

node1 = Node(0, 0, False, "MU")
node3 = Node(1, 1, False, "MU") 
node2 = Node(1, 0, False, "MU") # Local coordinates
node4 = Node(0, 0, True, "MU") # Global coordinates
node5 = Node(1, 1, True, "Outdoor")
node6 = Node(1, 0, True, "Outdoor")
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
algorithm = TotalPathfinder(data)

print("Node 1:", node1)
print("Node 2:", node2)
print("Node 3:", node3)
print("Node 4:", node4)
print("Node 5:", node5)
print("Node 6:", node6)
print(algorithm.find_shortest_path(node1, node6))


