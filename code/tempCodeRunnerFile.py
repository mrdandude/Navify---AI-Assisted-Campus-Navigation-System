data = DatabaseInitiator()
# database = data.get_database()

# a = time.time()
# updator = WeightCalculator()
# b = time.time()
# updator.calculate_weights(database, True, True)
# c = time.time()

# print("Time to make weight calculator: ", b-a)
# print("Time to run weight calculator: ", c-b)
# #total_alg = TotalPathfinder(database)
# start_node = list(database.adjacency_dict["Outdoor"].keys())[0]
# goal_node = list(database.adjacency_dict["Outdoor"].keys())[1000]

# algorithm = AStar()
# start = time.time()
# algorithm.find_path(start_node, goal_node, database.adjacency_dict["Outdoor"])
# print("Pathfinding time: ", time.time()-start)