from global_pathfinder import TotalPathfinder
from graph import Node, Edge
from database import Database
from local_pathfinder import AStar
from databaseLoader import DatabaseInitiator
import random
import time
from weightCalculator import WeightCalculator

node1 = Node(0, 0, False, "MU")
node3 = Node(1, 1, False, "MU") 
node2 = Node(1, 0, False, "MU") # Local coordinates for MU
node4 = Node(0, 0, True, "MU") # Global coordinates for MU
node5 = Node(1, 1, True, "Death Star") # Global coordinates for Death Star
node6 = Node(1, 0, True, "Outdoor")
edge1 = Edge(node1, node2, 3)
edge1a = Edge(node2, node1, 3)
edge2 = Edge(node1, node3, 9)
edge2a = Edge(node3, node1, 9)
edge3 = Edge(node2, node3, 5)
edge3a = Edge(node3, node2, 5)
edge4 = Edge(node4, node6, 10)
edge4a = Edge(node6, node4, 10)
edge5 = Edge(node5, node6, 1)
edge5a = Edge(node6, node5, 1)

node7 = Node(1, 0, False, "Death Star") # Local coordinates for Death Star
node8 = Node(0, 0, False, "Death Star")
node9 = Node(0, 1, False, "Death Star")
edge6 = Edge(node7, node8, 7)
edge6a = Edge(node8, node7, 7)  
edge7 = Edge(node8, node9, 2)
edge7a = Edge(node9, node8, 2)
edge8 = Edge(node7, node9, 10)
edge8a = Edge(node9, node7, 10)

node_dict = {"MU": [node1, node2, node3], 
              "Outdoor": [node4, node5, node6],
              "Death Star": [node7, node8, node9]}

edge_dict = {"MU": [edge1, edge2, edge3, edge1a, edge2a, edge3a], 
              "Outdoor": [edge4, edge5, edge4a, edge5a],
              "Death Star": [edge6, edge7, edge8, edge6a, edge7a, edge8a]}

indoor_entrance_dict = {"MU": [node2],
                        "Death Star": [node7]}

outdoor_entrance_dict = {"MU": [node4],
                         "Death Star": [node5]}

adjlist = {node1: [(node3, edge2), (node2, edge1)],
           node2: [(node1, edge1a), (node3, edge3)],
           node3: [(node1, edge2a), (node2, edge3a)],
           }

#algorithm = AStar()

#print(algorithm.find_path(node1, node3, adjlist))
#data = Database(node_dict, edge_dict, indoor_entrance_dict, outdoor_entrance_dict)
#algorithm = TotalPathfinder(data)

# print("Node 1:", node1)
# print("Node 2:", node2)
# print("Node 3:", node3)
# print("Node 4:", node4)
# print("Node 5:", node5)
# print("Node 6:", node6)
# print("Node 7:", node7)
# print("Node 8:", node8)
# print("Node 9:", node9)

#nodes = [node1, node2, node3, node4, node4, node6, node7, node8, node9]
#for i in range(len(nodes)):
    #for j in range(len(nodes)):
        #print(algorithm.find_shortest_path(nodes[i], nodes[j]))

data = DatabaseInitiator()
database = data.get_database()

#updator = WeightCalculator()
#updator.calculate_weights(database, True, True)

#total_alg = TotalPathfinder(database)
start_node = list(database.adjacency_dict["Outdoor"].keys())[0]
goal_node = list(database.adjacency_dict["Outdoor"].keys())[1000]

algorithm = AStar()
start = time.time()
algorithm.find_path(start_node, goal_node, database.adjacency_dict["Outdoor"])
print(time.time()-start)
#t, path = total_alg.find_shortest_path(start_node, goal_node)







