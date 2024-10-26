class TreeNode:


    def __init__(self, prev_node=None, time_to_reach_node=0.0, path_to_reach_node=None):

        self.prev_node = prev_node
        self.children = None  # Set to None to explicitly indicate no children initially
        self.time_to_reach_node = time_to_reach_node
        self.path_to_reach_node = path_to_reach_node if path_to_reach_node is not None else []

    def add_child(self, child_time, child_path):
        child = TreeNode(self, self.time_to_reach_node+child_time, self.path_to_reach_node+child_path)
        if self.children is None:
            self.children = []
        self.children.append(child)

    def __str__(self):
        return f"TreeNode with time to reach node: {self.time_to_reach_node}, Path length: {len(self.path_from_previous)}"

    def get_prev_node(self):
        return self.prev_node

    def get_children(self):
        return self.children if self.children is not None else []

    def get_time_to_reach_node(self):
        return self.time_to_reach_node

    def get_path_to_reach_node(self):
        return self.path_to_reach_node
    
    def get_last_path_node(self):
        return self.path_to_reach_node[-1]