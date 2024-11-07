from global_pathfinder import TotalPathfinder
from graph import Node, Edge
from database import Database
from local_pathfinder import AStar

node1 = Node(0, 0, False, "MU")
node3 = Node(1, 1, False, "MU") 
node2 = Node(1, 0, False, "MU") # Local coordinates for MU
node4 = Node(0, 0, True, "MU") # Global coordinates for MU
node5 = Node(1, 1, True, "Death Star") # Global coordinates for Death Star
node6 = Node(1, 0, True, "Outdoor")
edge1 = Edge(node1, node2, 3)
edge2 = Edge(node1, node3, 9)
edge3 = Edge(node2, node3, 5)
edge4 = Edge(node4, node6, 10)
edge5 = Edge(node5, node6, 1)

node7 = Node(1, 0, False, "Death Star") # Local coordinates for Death Star
node8 = Node(0, 0, False, "Death Star")
node9 = Node(0, 1, False, "Death Star")
edge6 = Edge(node7, node8, 7) 
edge7 = Edge(node8, node9, 2)
edge8 = Edge(node7, node9, 10)

node_dict = {"MU": [node1, node2, node3], 
              "Outdoor": [node4, node5, node6],
              "Death Star": [node7, node8, node9]}

edge_dict = {"MU": [edge1, edge2, edge3], 
              "Outdoor": [edge4, edge5],
              "Death Star": [edge6, edge7, edge8]}

indoor_entrance_dict = {"MU": [node2],
                        "Death Star": [node7]}

outdoor_entrance_dict = {"MU": [node4],
                         "Death Star": [node5]}

data = Database(node_dict, edge_dict, indoor_entrance_dict, outdoor_entrance_dict)
algorithm = TotalPathfinder(data)

print("Node 1:", node1)
print("Node 2:", node2)
print("Node 3:", node3)
print("Node 4:", node4)
print("Node 5:", node5)
print("Node 6:", node6)
print("Node 7:", node7)
print("Node 8:", node8)
print("Node 9:", node9)

# print(algorithm.find_shortest_path(node1, node2))

node_list = [node1, node2, node3, node4, node5, node6, node7, node8, node9]

for i in node_list:
    for j in node_list:
        algorithm.find_shortest_path(i, j)


""" 
# here, 'In' refers to any non-entrance/exit node
[Example] Start->Goal: Expected Value, Returned Value, Works?

In-to-In:
1->3: 8, 8, True
8->9: 2, 2, True

In-to-Entrance(Self):
1->2: 3, 3, True
6->4: 10, 10, True
6->5: 1, 1, True

Entrance(Self)-to-In:
2->1: 3, 3, True
4->6: 10, 10, True
5->6: 1, 1, True
7->8: 7, 7, True
7->9: 9, 9, True

Self-to-Self:
1->1: 0, 0, True
6->6: 0, 0, True
9->9: 0, 0, True

[Entrance] Self-to-Self:
2->2: 0, 0, True
4->4: 0, 0, True
5->5: 0, 0, True
7->7: 0, 0, True

[Outdoor, Intrabuilding] Entrance(1)-to-Entrance(2):
4->5: 11, 11, True

[Inter-Building] Entrance(1)-to-Entrance(2):
2->5: 11, 11, True
5->2: 11, 11, True
7->4: 11, 11, True
7->2: 11, 11, True

[Inter-Building] Entrance(1)-to-Entrance(Corresponding):
2->4: 0, 0, True
4->2: 0, 0, True
5->7: 0, 0, True
7->5: 0, 0, True

[Inter-Building] In-to-In:
1->6: 13, 13, True
1->9: 23, 23, True
6->1: 13, 13, True
6->9: 10, 10, True
9->1: 23, 23, True
9->6: 10, 10, True

[Inter-Building] In-to-Entrance(Other):
1->5: 14, 14, True
6->2: 10, 10, True
9->4: 20, 20, True
9->2: 20, 20, True
 

[Inter-Building] Entrance-to-In(Other Building, Corresponding):
4->3: 5, 5, True
5->8: 7, 7, True
5->9: 9, 9, True 
7->6: 1, 1, True
2->6: 10, 10, True
"""
