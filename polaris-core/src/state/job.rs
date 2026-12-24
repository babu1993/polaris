use super::node::Node;
use serde::{Deserialize, Serialize};
use std::sync::{OnceLock, RwLock};
use crate::pipe::transit::Transitable;
use crate::pipe::payload::Payload;

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct Job {
    job_id: u64,
    job_name: String,
    number_of_workers: usize,
    nodes: Vec<Node>,
    master_node: Option<usize>,

}

impl Job {
    pub fn new(job_id: u64, job_name: String, number_of_workers: usize) -> Self {
        Self {
            job_id,
            job_name,
            number_of_workers,
            nodes: Vec::new(),
            master_node: None
        }
    }

    pub fn default() -> Self {
        Self {
            job_id: 0,
            job_name: String::new(),
            number_of_workers: 0,
            nodes: Vec::new(),
            master_node: None,
        }
    }

    pub fn add_node(&mut self, node: Node) {
        if self.master_node.is_none() {
            self.master_node = Some(self.nodes.len());
        }
        self.nodes.push(node);
    }

    pub fn handle_payload(&mut self, payload: Payload) {
        if let Payload::JOB(job) = payload {
            self.job_id = job.job_id;
            self.job_name = job.job_name;
            self.number_of_workers = job.number_of_workers;
            self.nodes = job.nodes;
            self.master_node = self.master_node
        }
        println!("Handle Payload:\n{:#?}", self);
    }
}

impl Transitable for Job {
    fn make_payload(self) -> Payload {
        Payload::JOB(self)
    }
}
pub static JOB : OnceLock<RwLock<Job>> = OnceLock::new();