use std::fmt::Debug;
use serde::{Deserialize, Serialize};
use super::payload::Payload;

pub trait Transitable {
    fn make_payload(&self) -> Payload;

}