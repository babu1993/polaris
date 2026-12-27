use crate::pipe::payload::Payload;
use crate::state::job::JOB;
use postcard::from_bytes;
use std::io::{Error, ErrorKind, Read};
use std::net::{TcpListener, TcpStream};
use std::thread;
use std::time::Duration;

fn read_stream(stream: &mut TcpStream) -> std::io::Result<Payload> {
    let mut len_buf = [0u8; 4];

    if let Err(e) = stream.read_exact(&mut len_buf) {
        match e.kind() {
            ErrorKind::UnexpectedEof => {}
            ErrorKind::TimedOut | ErrorKind::WouldBlock => {
                eprintln!("Client timed out");
            }
            _ => {
                eprintln!("Failed to read length prefix: {}", e);
            }
        }
        return Err(e);
    }

    let len = u32::from_be_bytes(len_buf) as usize;
    let mut buffer = vec![0u8; len];
    stream.read_exact(&mut buffer)?;

    from_bytes(&mut buffer)
        .map_err(|e| Error::new(ErrorKind::InvalidData, format!("Payload error: {e}")))
}


pub fn handle_stream(mut stream: TcpStream) {
    let _ = stream.set_read_timeout(Some(Duration::from_secs(60)));
    loop {
        let result_payload = read_stream(&mut stream);
        if let Ok(payload) = result_payload {
            let mut job = JOB.get().unwrap().write().unwrap();
            job.handle_payload(payload)
        } else if let Err(e) = result_payload {
            break;
        }
    }
}
pub fn serve(port: u16) -> u16 {
    let listener = TcpListener::bind(format!("127.0.0.1:{}", port)).unwrap();
    let listening_port = listener.local_addr().unwrap().port();
    println!("Listening on {}", listener.local_addr().unwrap());
    let handle = thread::spawn(move || {
        for stream in listener.incoming() {
            match stream {
                Ok(stream) => {
                    thread::spawn(|| handle_stream(stream));
                }
                Err(e) => {println!("Connection failed: {}", e);}
            }
        }
    });
    listening_port
}