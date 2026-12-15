use anyhow::{Result, ensure};
use serde::{Deserialize, Serialize};

pub const MAX_BYTES: usize = 8 * 1024 * 1024;

#[derive(Debug, Deserialize, Serialize, Clone, Copy)]
#[serde(deny_unknown_fields)]
pub struct Pose {
    pub kind: usize,
    pub x: f64,
    pub y: f64,
    pub radians: f64,
    pub reflected: bool,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields, rename_all = "camelCase")]
pub struct Request {
    pub width: f64,
    pub height: f64,
    pub target: usize,
    pub quantities: Vec<usize>,
    pub demand: Vec<usize>,
    pub vertices: Vec<Vec<(f64, f64)>>,
    pub radii: Vec<f64>,
    pub poses: Vec<Pose>,
    pub seed: u64,
    pub workers: usize,
    pub budget_ms: u64,
}

impl Request {
    pub fn check(&self) -> Result<()> {
        let n = self.demand.len();
        ensure!(
            (1..=30).contains(&n)
                && self.quantities.len() == n
                && self.vertices.len() == n
                && self.radii.len() == n,
            "type dimensions"
        );
        ensure!(
            self.width > 0.
                && self.height > 0.
                && self.target > 0
                && self.workers == 2
                && (1..=110000).contains(&self.budget_ms),
            "bad budget or dimensions"
        );
        let mut counts = vec![0usize; n];
        for p in &self.poses {
            ensure!(p.kind < n && !p.reflected, "unknown type or reflected pose");
            counts[p.kind] += 1;
        }
        for (i, &q) in self.quantities.iter().enumerate() {
            ensure!(
                (1..=40).contains(&q)
                    && q.checked_mul(self.target) == Some(self.demand[i])
                    && counts[i] == self.demand[i] - q,
                "bad demand or incumbent"
            );
            ensure!(
                if self.radii[i] == 0. {
                    (3..=256).contains(&self.vertices[i].len())
                } else {
                    self.radii[i] >= 1. && self.vertices[i].is_empty()
                },
                "wrong geometry"
            );
        }
        ensure!(self.quantities.iter().sum::<usize>() <= 40, "set size");
        // Sparrow clones a triangular matrix of two f32s per pair for each worker.
        // Refuse oversized experiments before allocating those trackers.
        ensure!(
            self.demand.iter().sum::<usize>() <= 4096,
            "E0 tracker capacity"
        );
        Ok(())
    }
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Response {
    pub target: usize,
    pub poses: Vec<Pose>,
    pub raw_width: f32,
    pub raw_height: f32,
    pub initial_loss: f32,
    pub loss: f32,
    pub iterations: usize,
    pub moves: usize,
    pub evaluations: usize,
    pub elapsed_ms: u64,
    pub expired: bool,
}
