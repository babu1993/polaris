mod polaris_expressions;
mod state;
mod pipe;

use std::path::PathBuf;
use std::thread;
use std::time::Duration;
use crate::pipe::transit::Transitable;
use pipe::inlet::serve;
use pipe::outlet::send_payload;
use pyo3::exceptions::PyRuntimeError;
use pyo3::prelude::*;
use pyo3_polars::PolarsAllocator;
use state::job::{JOB as JobState, Job};
use state::node::{Node, NodeStatus};
use std::sync::RwLock;

#[global_allocator]
static ALLOC: PolarsAllocator = PolarsAllocator::new();

fn wait_for_nodes(number_of_workers: usize, wait_sec: u64) -> PyResult<()> {
    let max_attempts = 5;
    let mut wait_secs = wait_sec;
    let mut connected = false;

    for attempt in 1..=max_attempts {
        // Acquire and immediately drop the read lock on each iteration
        // so the `serve` thread can acquire a write lock to register workers.
        let node_count = {
            let job_state = JobState
                .get()
                .ok_or_else(|| PyRuntimeError::new_err("Polaris is not initialized"))?
                .read()
                .map_err(|_| PyRuntimeError::new_err("Failed to acquire read lock on JobState"))?;
            job_state.get_node_count()
        };

        if node_count == number_of_workers + 1 {
            connected = true;
            break;
        }

        println!(
            "Attempt {}/{}: waiting for workers ({}/{} connected), retrying in {}s...",
            attempt, max_attempts, node_count, number_of_workers, wait_secs
        );

        if attempt < max_attempts {
            thread::sleep(Duration::from_secs(wait_secs));
            wait_secs *= 2; // Exponential backoff: 1s, 2s, 4s, 8s
        }
    }

    if !connected {
        return Err(PyRuntimeError::new_err(format!(
            "Timed out waiting for {} workers after {} attempts",
            number_of_workers, max_attempts
        )));
    }
    Ok(())
}

#[pyfunction]
pub fn initialize_polaris(
    name: String,
    id: u64,
    number_of_workers: usize,
    is_master: bool,
    master_endpoint: String,
) -> PyResult<()> {
    println!("Initializing polaris");
    let port: u16 = serve(0);
    if is_master {
        let mut job = Job::new(id, name, number_of_workers);
        let mut node = Node::this_node(port);
        node.make_it_master();
        job.add_node(node);
        println!("{:#?}", job);
        JobState
            .set(RwLock::new(job))
            .map_err(|_| PyRuntimeError::new_err("Polaris is already initialized"))?;
        wait_for_nodes(number_of_workers, 5)?;
        let job_state = JobState.get().ok_or_else(|| PyRuntimeError::new_err("Polaris is not initialized"))?
            .read().map_err(|_| PyRuntimeError::new_err("Failed to acquire read lock on JobState"))?;
        let job_state_payload = job_state.make_payload();
        for node in job_state.get_nodes(){
            let temp_node = node.clone();
            let res = send_payload(&job_state_payload, temp_node);
            if let Err(_) = res {
                return Err(PyRuntimeError::new_err("Error syncing job state"));
            }
        }
    } else {
        let job = Job::new(id, name, 0);
        println!("{:#?}", job);
        JobState
            .set(RwLock::new(job))
            .map_err(|_| PyRuntimeError::new_err("Polaris is already initialized"))?;

        println!("Registering worker to polaris master");
        let worker_node = Node::this_node(port);
        let master_node = Node::new(master_endpoint, true, String::new(), NodeStatus::Active);

        send_payload(&worker_node.make_payload(), master_node)?;
        println!("Getting state from master node");
        wait_for_nodes(number_of_workers, 5)?;
    }
    Ok(())
}

#[pyfunction]
pub fn write_job_manifest(path: PathBuf) -> PyResult<()> {
    let job_state = JobState.get().unwrap().read().map_err(
        |_| PyRuntimeError::new_err("Failed to acquire read lock on JobState"))?;
    job_state.write_job_report(&path).map_err(
        |_| PyRuntimeError::new_err("Error writing job manifest"))
}

#[pymodule]
pub fn polaris_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(initialize_polaris, m)?)?;
    Ok(())
}