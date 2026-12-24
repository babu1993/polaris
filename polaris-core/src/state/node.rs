use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize, Clone)]
pub enum NodeStatus {
    Active,
    Inactive,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct Node {
    endpoint: String,
    is_master: bool,
    node_id: String,
    status: NodeStatus,
}

impl Node {
    pub fn new(endpoint: String, is_master: bool, node_id: String, status: NodeStatus) -> Node {
        Node {
            endpoint,
            is_master,
            node_id,
            status,
        }
    }
}