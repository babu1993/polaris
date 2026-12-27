use std::env;
use serde::{Deserialize, Serialize};
use crate::pipe::payload::Payload;
use crate::pipe::transit::Transitable;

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

    pub fn this_node(port: u16) -> Node {
        let ip = env::var("POLARIS_HOST_IP").expect("HOST_IP is not set");
        let node_id = env::var("POLARIS_NODE_ID").expect("POLARIS_NODE_ID is not set");
        let endpoint = format!("{}:{}", ip, port);
        Node {
            endpoint,
            is_master: false,
            node_id,
            status: NodeStatus::Active
        }
    }

    pub fn make_it_master(&mut self) {
        self.is_master = true;
    }

    pub fn get_endpoint(&self) -> String {
        self.endpoint.clone()
    }
}
impl Transitable for Node {
    fn make_payload(&self) -> Payload {
        Payload::NODE(self.clone())
    }
}