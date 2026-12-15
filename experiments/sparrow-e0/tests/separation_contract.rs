use serde_json::{Value, json};
use std::{
    io::Write,
    process::{Command, Stdio},
};

fn run(r: Value) -> Value {
    let mut child = Command::new(env!("CARGO_BIN_EXE_sparrow-e0"))
        .env("RAYON_NUM_THREADS", "2")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut input = child.stdin.take().unwrap();
    writeln!(input, "{r}").unwrap();
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    let result: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(result["expired"], false);
    assert_eq!(result["target"], r["target"]);
    assert_eq!(
        result["rawWidth"].as_f64().unwrap(),
        r["width"].as_f64().unwrap() + 2.
    );
    assert_eq!(
        result["rawHeight"].as_f64().unwrap(),
        r["height"].as_f64().unwrap() + 2.
    );
    result
}

#[test]
fn a17_overlapping_square_has_a_feasible_separation() {
    let result = run(
        json!({"width":20,"height":10,"target":2,"quantities":[1],"demand":[2],
        "vertices":[[[0,0],[5,0],[5,5],[0,5]]],"radii":[0],
        "poses":[{"kind":0,"x":7,"y":2,"radians":0,"reflected":false}],
        "seed":1,"workers":2,"budgetMs":5000}),
    );
    assert!(result["initialLoss"].as_f64().unwrap() > 0.);
    assert_eq!(result["loss"], 0.);
    assert_eq!(result["poses"].as_array().unwrap().len(), 2);
    assert!(result["moves"].as_u64().unwrap() > 0);
    println!("A17 {result}");
}

#[test]
fn a15_a25_exact_demand_after_movement() {
    let mut poses = Vec::new();
    for i in 0..5 {
        poses.push(
            json!({"kind":if i<2 {0}else{1},"x":10+10*i,"y":15,"radians":0,"reflected":false}),
        );
    }
    let result = run(
        json!({"width":100,"height":60,"target":2,"quantities":[2,3],"demand":[4,6],
        "vertices":[[[0,0],[5,0],[5,5],[0,5]],[]],"radii":[0,2],"poses":poses,
        "seed":1,"workers":2,"budgetMs":5000}),
    );
    let poses = result["poses"].as_array().unwrap();
    assert_eq!(poses.len(), 10);
    assert_eq!(poses.iter().filter(|p| p["kind"] == 0).count(), 4);
    assert_eq!(poses.iter().filter(|p| p["kind"] == 1).count(), 6);
    assert!(poses.iter().all(|p| p["reflected"] == false));
}
