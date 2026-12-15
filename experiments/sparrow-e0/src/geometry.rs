use crate::contract::{Pose, Request};
use anyhow::{Result, ensure};
use jagua_rs::geometry::DTransformation;
use jagua_rs::io::ext_repr::{ExtItem, ExtOrientation, ExtRotation, ExtSPolygon, ExtShape};
use jagua_rs::io::import::{Importer, ext_to_int_transformation};
use jagua_rs::probs::spp::{
    entities::{SPPlacement, SPProblem},
    io::{ext_repr, import_instance},
};
use sparrow::config::DEFAULT_SPARROW_CONFIG;
use std::f64::consts::{PI, TAU};

// Test the actual f32 supporting edges in f64. Grow only the proxy radius
// by one f32 ULP per retry, never the physical disk, gap or sheet.
pub fn disk(radius: f64) -> Result<Vec<(f32, f32)>> {
    let mut outer = (radius / (PI / 128.).cos()) as f32;
    for _ in 0..16 {
        let ring: Vec<_> = (0..128)
            .map(|k| {
                let (s, c) = (TAU * k as f64 / 128.).sin_cos();
                ((c * outer as f64) as f32, (s * outer as f64) as f32)
            })
            .collect();
        if ring
            .iter()
            .zip(ring.iter().cycle().skip(1))
            .all(|(&(x, y), &(u, v))| {
                let (x, y, u, v) = (x as f64, y as f64, u as f64, v as f64);
                x * v - y * u > radius * (u - x).hypot(v - y) * (1. + 1e-12)
            })
        {
            return Ok(ring);
        }
        outer = outer.next_up();
    }
    anyhow::bail!("circle proxy containment failed")
}

pub fn import(req: &Request) -> Result<SPProblem> {
    let mut items = Vec::new();
    for (i, &demand) in req.demand.iter().enumerate() {
        let points = if req.radii[i] > 0. {
            disk(req.radii[i])?
        } else {
            req.vertices[i]
                .iter()
                .map(|&(x, y)| (x as f32, y as f32))
                .collect()
        };
        ensure!(
            points.iter().all(|(x, y)| x.is_finite() && y.is_finite()),
            "coordinate overflow"
        );
        items.push(ext_repr::ExtItem {
            demand: demand as u64,
            base: ExtItem {
                id: i as u64,
                min_quality: None,
                shape: ExtShape::SimplePolygon(ExtSPolygon(points)),
                orientation: ExtOrientation {
                    rotation: ExtRotation::Continuous {},
                    reflection_axes: vec![],
                },
            },
        });
    }
    let ext = ext_repr::ExtSPInstance {
        name: "e0".into(),
        items,
        strip_height: (req.height + 2.) as f32,
        min_item_separation: 1.,
    };
    let importer = Importer::new(DEFAULT_SPARROW_CONFIG.cde_config, None, None);
    let mut instance = import_instance(&importer, &ext)?;
    // Replace the derived area-based width before creating even the first layout.
    instance.base_strip.set_width((req.width + 2.) as f32);
    SPProblem::new(instance)
}

pub fn place(prob: &mut SPProblem, pose: Pose) -> Result<()> {
    let i = pose.kind;
    ensure!(
        !pose.reflected && prob.item_demand_qtys().get(i).is_some_and(|&n| n > 0),
        "unexpected occurrence"
    );
    let ext = DTransformation::new(
        pose.radians as f32,
        ((pose.x + 1.) as f32, (pose.y + 1.) as f32),
    );
    let pre = &prob.instance().item(i).shape_orig().pre_transform;
    let dt = ext_to_int_transformation(&ext, pre);
    prob.place_item(SPPlacement {
        item_idx: i,
        d_transf: dt,
    });
    Ok(())
}

pub fn export(sol: &jagua_rs::probs::spp::entities::SPSolution) -> Result<Vec<Pose>> {
    let result = jagua_rs::probs::spp::io::export(sol, sol.time_stamp);
    result
        .layout
        .placed_items
        .into_iter()
        .map(|p| {
            let t = p.transformation;
            let (x, y) = t.translation;
            ensure!(
                !t.reflected && x.is_finite() && y.is_finite() && t.rotation.is_finite(),
                "invalid transform"
            );
            Ok(Pose {
                kind: p.item_id as usize,
                x: x as f64 - 1.,
                y: y as f64 - 1.,
                radians: (t.rotation as f64).to_radians(),
                reflected: false,
            })
        })
        .collect()
}
