use std::io::{Error, ErrorKind, Write};
use crate::pipe::payload::Payload;
use crate::state::node::Node;
use std::net::TcpStream;
use std::time::Duration;
use postcard::{from_bytes, to_allocvec};
use serde::{Deserialize, Serialize};

pub fn send_payload(payload: &Payload, to_node: Node) -> Result<(), Error> {
    let mut stream = TcpStream::connect(to_node.get_endpoint())?;
    stream.set_read_timeout(Some(Duration::from_secs(5)))?;
    stream.set_write_timeout(Some(Duration::from_secs(5)))?;
    let message_result = to_allocvec(payload);
    if let Err(e) = message_result {
        println!("Error sending message: {:?}", e);
        return Err(Error::new(ErrorKind::InvalidInput, e.to_string()));
    }
    let message = message_result.unwrap();
    let len = message.len() as u32;
    stream.write_all(&len.to_be_bytes())?;
    stream.write_all(&message)?;
    stream.flush()?;
    Ok(())
}