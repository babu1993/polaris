use std::fs;
use std::io::{Result, Write, Error, ErrorKind};
use std::path::Path;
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

    pub fn get_node_count(&self) -> usize {
        self.nodes.len()
    }

    pub fn get_nodes(&self) -> &Vec<Node> {
        &self.nodes
    }

    pub fn handle_payload(&mut self, payload: Payload) {
        if let Payload::JOB(job) = payload {
            self.job_id = job.job_id;
            self.job_name = job.job_name;
            self.number_of_workers = job.number_of_workers;
            self.nodes = job.nodes;
            self.master_node = job.master_node
        }
        else if let Payload::NODE(node) = payload {
            self.nodes.push(node);
        }
        println!("Handle Payload:\n{:#?}", self);
    }

    pub fn write_job_report<P: AsRef<Path>>(&self, path: P) -> Result<()>{
        let json = serde_json::to_string_pretty(self).map_err(
            |e| {Error::new(ErrorKind::InvalidData, e.to_string())})?;
        fs::write(path, json)
    }
}

impl Transitable for Job {
    fn make_payload(&self) -> Payload {
        Payload::JOB(self.clone())
    }
}
pub static JOB : OnceLock<RwLock<Job>> = OnceLock::new();