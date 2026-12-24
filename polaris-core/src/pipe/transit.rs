use super::payload::Payload;

pub trait Transitable {
    fn make_payload(self) -> Payload;

}