#[path = "../src/contract.rs"]
#[allow(dead_code)]
mod contract;
#[path = "../src/geometry.rs"]
mod geometry;
use contract::{Pose, Request};
use geometry::{export, import, place};
use std::f64::consts::TAU;

fn shape(vertices: Vec<(f64, f64)>, radius: f64) -> Request {
    Request {
        width: 6000.,
        height: 1500.,
        target: 1,
        quantities: vec![2],
        demand: vec![2],
        vertices: vec![vertices],
        radii: vec![radius],
        poses: vec![],
        seed: 1,
        workers: 2,
        budget_ms: 5000,
    }
}
fn square() -> Vec<(f64, f64)> {
    vec![(0., 0.), (5., 0.), (5., 5.), (0., 5.)]
}
fn pose(x: f64, y: f64) -> Pose {
    Pose {
        kind: 0,
        x,
        y,
        radians: 0.,
        reflected: false,
    }
}

#[test]
fn a03_a04_actual_insets_and_edge_contacts() {
    let mut req = shape(vec![(0., 0.), (10., 0.), (10., 5.), (0., 5.)], 0.);
    req.width = 10.;
    req.height = 5.;
    req.demand[0] = 1;
    req.quantities[0] = 1;
    let mut p = import(&req).unwrap();
    assert_eq!(p.strip_width(), 12.);
    assert_eq!(p.strip().fixed_height, 7.);
    let b = p.layout().container().outer_cd().bbox();
    assert_eq!((b.x_min, b.y_min, b.x_max, b.y_max), (0.5, 0.5, 11.5, 6.5));
    place(&mut p, pose(0., 0.)).unwrap();
    let item = p.layout().placed_items().values().next().unwrap();
    let cfg = &item.item().shape_orig().modify_config;
    assert!(cfg.simplify_tolerance.is_none() && cfg.narrow_concavity_cutoff.is_none());
    assert_eq!(cfg.offset, Some(0.5));
    let bb = item.shape().bbox();
    assert_eq!(
        (bb.x_min, bb.y_min, bb.x_max, bb.y_max),
        (0.5, 0.5, 11.5, 6.5)
    );
    let r = export(&p.save()).unwrap()[0];
    assert_eq!((r.x, r.y), (0., 0.));
    println!(
        "A04 edge contact vector_valid=true proxy_clear={}",
        p.layout().is_collision_free()
    );
}

#[test]
fn a07_disk_actual_f32_edges_enclose_original() {
    for r in [1., 2., 50., 291., 750.] {
        let pts = geometry::disk(r).unwrap();
        assert_eq!(pts.len(), 128);
        let mut min = f64::INFINITY;
        let mut max = 0_f64;
        for k in 0..128 {
            let (x, y) = pts[k];
            let (a, b) = pts[(k + 1) % 128];
            let (x, y, a, b) = (x as f64, y as f64, a as f64, b as f64);
            let normal = ((b - y), x - a);
            min = min.min((normal.0 * x + normal.1 * y) / normal.0.hypot(normal.1));
            max = max.max(x.hypot(y));
        }
        assert!(min >= r && max - r < r * 0.000302);
        println!(
            "disk r={r} min_apothem={min:.10} max_excess={:.10}",
            max - r
        );
    }
}

#[test]
fn a05_a06_a07_a08_a19_ten_thousand_pairs() {
    for disk in [true, false] {
        let req = if disk {
            shape(vec![], 1.)
        } else {
            shape(square(), 0.)
        };
        let mut p = import(&req).unwrap();
        let mut fp = 0;
        let mut fn_count = 0;
        let mut positives = 0;
        let mut gaps = [(0, 0); 5];
        for k in 0..5000 {
            let gap = [0.999, 0.999999, 1.0, 1.001, 0.1 + (k % 100) as f64 / 50.][k % 5];
            let x = 10. + ((k * 313) % 5800) as f64 + 0.123456;
            let y = 9. + ((k * 31) % 1400) as f64;
            place(&mut p, pose(x, y)).unwrap();
            let size = if disk { 2. } else { 5. };
            let x2 = x + size + gap;
            place(&mut p, pose(x2, y)).unwrap();
            // Scalar analytic and axis-aligned reference independent of Jagua.
            let conflict = x2 - x < size + 1. - 1e-6;
            let proxy = !p.layout().is_collision_free();
            positives += conflict as usize;
            fp += (proxy && !conflict) as usize;
            fn_count += (!proxy && conflict) as usize;
            gaps[k % 5].0 += (proxy && !conflict) as usize;
            gaps[k % 5].1 += (!proxy && conflict) as usize;
            if gap == 0.999 {
                assert!(proxy);
            }
            if gap == 1.001 {
                assert!(!proxy);
            }
            let keys: Vec<_> = p.layout().placed_items().keys().collect();
            for key in keys {
                p.remove_item(key);
            }
        }
        println!(
            "pairs disk={disk} n=5000 vector_conflicts={positives} proxy_fp={fp} proxy_fn={fn_count} by_gap={gaps:?}"
        );
        assert!(positives >= 1000 && positives < 5000);
    }
}

#[test]
fn a11_a19_thousand_external_internal_external_round_trips() {
    let mut req = shape(
        vec![(0., 0.), (27.25, 0.), (17.05, 7.2), (13., 3.), (0., 11.)],
        0.,
    );
    req.demand[0] = 1;
    req.quantities[0] = 1;
    let mut p = import(&req).unwrap();
    let mut max = 0_f64;
    let mut sum = 0.;
    let mut above = 0;
    let mut returned = Vec::new();
    for k in 0..1000 {
        let mut a = pose(
            80. + ((k * 571) % 5830) as f64 + 0.123456,
            40. + ((k * 131) % 1390) as f64 + 0.654321,
        );
        a.radians = TAU * (k as f64) / 1000.;
        place(&mut p, a).unwrap();
        let b = export(&p.save()).unwrap()[0];
        returned.push(b);
        assert!(!b.reflected && b.kind == 0);
        let mut err = 0_f64;
        for &(x, y) in &req.vertices[0] {
            let world = |t: Pose| {
                let (s, c) = t.radians.sin_cos();
                (t.x + x * c - y * s, t.y + x * s + y * c)
            };
            let (u, v) = world(a);
            let (w, z) = world(b);
            err = err.max((u - w).hypot(v - z));
        }
        above += (err > 1e-6) as usize;
        max = max.max(err);
        sum += err;
        let key = p.layout().placed_items().keys().next().unwrap();
        p.remove_item(key);
    }
    println!(
        "roundtrips=1000 max_vertex_mm={max:.10} mean_max_mm={:.10} above_1e-6={above}",
        sum / 1000.
    );
    assert!(max < 0.002); // conversion diagnostic, never the publication tolerance
    if let Some(path) = std::env::var_os("NESTING_E0_ROUNDTRIPS") {
        std::fs::write(path, serde_json::to_vec(&returned).unwrap()).unwrap();
    }
}

#[test]
fn a10_a20_narrow_slit_is_a_search_limitation() {
    let mut req = shape(
        vec![
            (0., 0.),
            (12., 0.),
            (12., 12.),
            (6.4, 12.),
            (6.4, 3.),
            (5.6, 3.),
            (5.6, 12.),
            (0., 12.),
        ],
        0.,
    );
    req.quantities[0] = 1;
    req.demand[0] = 1;
    let mut p = import(&req).unwrap();
    place(&mut p, pose(10., 10.)).unwrap();
    let item = p.instance().item(0);
    assert_eq!(
        item.shape_orig().modify_config.narrow_concavity_cutoff,
        None
    );
    assert!(item.shape_cd().area() > item.area());
    println!(
        "slit=0.8 original_area={} offset_area={}",
        item.area(),
        item.shape_cd().area()
    );
}

#[test]
fn a12_a16_invalid_incumbent_and_demand_are_rejected() {
    let mut r = shape(square(), 0.);
    r.check().unwrap();
    r.target = 2;
    assert!(r.check().is_err());
    r.demand[0] = 4;
    r.poses = vec![pose(1., 1.), pose(8., 1.)];
    r.check().unwrap();
    r.poses[1].reflected = true;
    assert!(r.check().is_err());
    r.poses.pop();
    assert!(r.check().is_err());
    r.target = 2049;
    r.demand[0] = 4098;
    r.poses = vec![pose(1., 1.); 4096];
    assert!(r.check().is_err());
}

#[test]
fn a08_a19_mixed_analytic_circle_and_square() {
    let mut req = shape(square(), 0.);
    req.radii.push(1.);
    req.vertices.push(vec![]);
    req.demand = vec![1, 1];
    req.quantities = vec![1, 1];
    let mut p = import(&req).unwrap();
    let (mut fp, mut missed, mut conflicts) = (0, 0, 0);
    let mut min_inset = f64::INFINITY;
    for k in 0..1000 {
        let x = 10.123456 + (k * 311 % 5700) as f64;
        let gap = [0.999, 0.9999995, 1., 1.0001, 1.001][k % 5];
        let mut disk = pose(x + 6. + gap, 102.5);
        disk.kind = 1;
        disk.radians = TAU * k as f64 / 1000.;
        place(&mut p, pose(x, 100.)).unwrap();
        place(&mut p, disk).unwrap();
        let collision = !p.layout().is_collision_free();
        let conflict = disk.x - (x + 5.) < 2. - 1e-6;
        fp += (collision && !conflict) as usize;
        missed += (!collision && conflict) as usize;
        conflicts += conflict as usize;
        let pi = p
            .layout()
            .placed_items()
            .values()
            .find(|v| v.item().idx() == 1)
            .unwrap();
        let pts = pi.shape().vertices();
        for (a, b) in pts.iter().zip(pts.iter().cycle().skip(1)) {
            let (dx, dy) = (b.0 as f64 - a.0 as f64, b.1 as f64 - a.1 as f64);
            let (u, v) = (a.0 as f64 - disk.x - 1., a.1 as f64 - disk.y - 1.);
            min_inset = min_inset.min((u * dy - v * dx).abs() / dx.hypot(dy));
        }
        let keys: Vec<_> = p.layout().placed_items().keys().collect();
        for key in keys {
            p.remove_item(key);
        }
    }
    println!(
        "mixed n=1000 conflicts={conflicts} proxy_fp={fp} proxy_fn={missed} min_inflated_edge_distance={min_inset:.10}"
    );
    assert!(min_inset >= 1.);
    assert_eq!(conflicts, 200);
}

#[test]
fn a14_full_collinear_input_and_a11_shifted_anchor() {
    let mut points: Vec<_> = (0..254).map(|i| (i as f64, 0.)).collect();
    points.extend([(253., 2.), (0., 2.)]);
    let mut req = shape(points, 0.);
    req.demand[0] = 1;
    req.quantities[0] = 1;
    let mut p = import(&req).unwrap();
    let mut a = pose(5500.123456, 507.654321);
    a.radians = 0.847;
    place(&mut p, a).unwrap();
    let b = export(&p.save()).unwrap()[0];
    assert!((b.x - a.x).hypot(b.y - a.y) < 0.001);
    assert!((b.radians - a.radians).abs() < 1e-6);
    assert_eq!(req.vertices[0].len(), 256);
}
