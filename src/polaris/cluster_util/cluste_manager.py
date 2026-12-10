import os

class ClusterManager:
    def __init__(self, run_name: str=""):
        self.run_name = run_name if run_name else f"{os.getpid()}_polaris"
        self.node_name = os.getenv("POLARIS_NODE_NAME")
        self.is_master_flag = os.getenv("POLARIS_IS_MASTER") == "true"

    def get_node_name(self) -> str|None:
        return self.node_name

    def is_master(self)-> bool:
        return self.is_master_flag

    def get_run_name(self) -> str|None:
        return self.run_name
