mod polaris_expressions;
mod state;
mod pipe;

use polars::prelude::*;
use pyo3::prelude::*;
use pyo3_polars::PolarsAllocator;
use std::sync::RwLock;
use pyo3::exceptions::PyRuntimeError;
use state::job::*;
use polaris_expressions::functions::*;

#[global_allocator]
static ALLOC: PolarsAllocator = PolarsAllocator::new();


#[pyfunction]
fn initialize_polaris(name: String, id: u64, number_of_workers: usize, is_master: bool) -> PyResult<()> {
    println!("Initializing polaris");
    let job: Job;
    if(is_master) {
        job = Job::new(id, name, number_of_workers);
    }
    else {
        println!("Getting state from master node");
        job = Job::new(id, name, 0);
    }

    println!("{:#?}", job);
    JOB.set(RwLock::new(job)).map_err(|_| PyRuntimeError::new_err("Polaris is already initialized"))?;
    Ok(())
}

#[pymodule]
fn polaris_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(initialize_polaris, m)?)?;
    Ok(())
}