use serde::{Deserialize, Serialize};
use crate::state::job::*;
use crate::state::node::*;


#[derive(Debug, Serialize, Deserialize)]
pub enum Payload {
    JOB(Job),
    NODE(Node)
}

