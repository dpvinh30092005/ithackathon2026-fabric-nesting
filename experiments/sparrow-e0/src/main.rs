mod contract;
mod geometry;
mod separation;
mod termination;

use anyhow::{Result, ensure};
use contract::{MAX_BYTES, Request};
use std::io::{self, BufRead, Read, Write};
use std::sync::{
    Arc,
    atomic::{AtomicBool, Ordering},
};
use std::time::Instant;

fn main() -> Result<()> {
    let start = Instant::now();
    let mut message = Vec::new();
    io::stdin()
        .lock()
        .take((MAX_BYTES + 1) as u64)
        .read_until(b'\n', &mut message)?;
    ensure!(
        message.len() <= MAX_BYTES && message.last() == Some(&b'\n'),
        "truncated or oversized request"
    );
    let request: Request = serde_json::from_slice(&message)?;
    request.check()?;
    // EOF after one request is the parent's cooperative stop signal.
    let stop = Arc::new(AtomicBool::new(false));
    let signal = stop.clone();
    std::thread::spawn(move || {
        let _ = io::stdin().read(&mut [0u8]);
        signal.store(true, Ordering::Release);
    });
    let reply = separation::separate_target(&request, start, stop)?;
    let mut bytes = serde_json::to_vec(&reply)?;
    bytes.push(b'\n');
    ensure!(bytes.len() <= MAX_BYTES, "oversized response");
    io::stdout().lock().write_all(&bytes)?;
    Ok(())
}
