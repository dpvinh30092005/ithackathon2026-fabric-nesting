use crate::{
    contract::{Pose, Request, Response},
    geometry,
    termination::{Audit, Stop},
};
use anyhow::{Context, Result, ensure};
use jagua_rs::probs::spp::entities::SPProblem;
use rand::{RngExt, SeedableRng, rngs::Xoshiro256PlusPlus};
use sparrow::{
    config::DEFAULT_SPARROW_CONFIG, optimizer::separator::Separator, util::terminator::Terminator,
};
use std::{
    sync::{Arc, atomic::AtomicBool},
    time::{Duration, Instant},
};

fn build_target(req: &Request, stop: &Stop) -> Result<SPProblem> {
    let mut problem = geometry::import(req)?;
    for &pose in &req.poses {
        ensure!(!stop.kill(), "expired during import");
        geometry::place(&mut problem, pose)?;
    }
    let mut rng = Xoshiro256PlusPlus::seed_from_u64(req.seed ^ 0xbad5eed);
    for (kind, &quantity) in req.quantities.iter().enumerate() {
        for _ in 0..quantity {
            ensure!(!stop.kill(), "expired during initialization");
            let radians = rng.random::<f64>() * std::f64::consts::TAU;
            let (s, c) = radians.sin_cos();
            let r = req.radii[kind];
            let (mut left, mut bottom, mut right, mut top) = (-r, -r, r, r);
            for &(x, y) in &req.vertices[kind] {
                let (u, v) = (x * c - y * s, x * s + y * c);
                left = left.min(u);
                bottom = bottom.min(v);
                right = right.max(u);
                top = top.max(v);
            }
            // A too-wide orientation starts in conflict. It cannot prove infeasibility.
            let x = -left + rng.random::<f64>() * (req.width - right + left).max(0.);
            let y = -bottom + rng.random::<f64>() * (req.height - top + bottom).max(0.);
            geometry::place(
                &mut problem,
                Pose {
                    kind,
                    x,
                    y,
                    radians,
                    reflected: false,
                },
            )?;
        }
    }
    ensure!(
        problem.item_demand_qtys().iter().all(|&q| q == 0),
        "incomplete target"
    );
    Ok(problem)
}

pub fn separate_target(req: &Request, start: Instant, signal: Arc<AtomicBool>) -> Result<Response> {
    let stop = Stop {
        until: start + Duration::from_millis(req.budget_ms),
        signal,
    };
    let problem = build_target(req, &stop)?;
    let mut audit = Audit {
        width: (req.width + 2.) as f32,
        height: (req.height + 2.) as f32,
        demand: &req.demand,
        result: None,
        valid: true,
    };
    ensure!(audit.check(&problem.save()), "initial layout contract");
    let mut config = DEFAULT_SPARROW_CONFIG.expl_cfg.separator_config;
    config.n_workers = req.workers;
    let mut sep = Separator::new(problem, Xoshiro256PlusPlus::seed_from_u64(req.seed), config);
    let initial_loss = sep.ct.get_total_loss();
    let (best, tracker) = sep.separate(&stop, &mut audit);
    let loss = tracker.get_total_loss();
    ensure!(
        audit.valid
            && audit.check(&best)
            && audit.check(&sep.prob.save())
            && sep.prob.item_demand_qtys().iter().all(|&q| q == 0)
            && initial_loss.is_finite()
            && loss.is_finite(),
        "separator changed sheet or quantities"
    );
    let stats = audit.result.context("missing listener result")?;
    let poses = geometry::export(&best)?;
    Ok(Response {
        target: req.target,
        poses,
        raw_width: audit.width,
        raw_height: audit.height,
        initial_loss,
        loss,
        iterations: stats.iterations,
        moves: stats.total_moves,
        evaluations: stats.total_evals,
        elapsed_ms: start.elapsed().as_millis() as u64,
        expired: stop.kill(),
    })
}
