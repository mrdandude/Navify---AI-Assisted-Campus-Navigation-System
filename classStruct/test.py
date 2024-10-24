from FindTotalPath import FindTotalPath
from database import node1, node6

algorithm = FindTotalPath()

algorithm.create_tree(node1, node6)
print(algorithm.get_path())


