use rpi_ai::providers::faux::{FauxProvider, FauxScript};
use rpi_harness::agent_harness::{AgentHarness, AgentLane, HarnessRunOutcome};
use rpi_harness::events::{RunEndEvent, RunEndOutcome, RunStartEvent};
use rpi_harness::types::AgentHarnessOptions;
use std::sync::mpsc;

#[tokio::main]
async fn main() {
    let provider = FauxProvider::new(FauxScript::new().with_text("Done"));
    let harness = AgentHarness::create(AgentHarnessOptions {
        model: provider.default_model().clone(),
        models: vec![provider],
        ..Default::default()
    })
    .await
    .expect("create harness");

    let (starts, start_rx) = mpsc::channel();
    let (ends, end_rx) = mpsc::channel();
    let _start_guard = harness.events().on::<RunStartEvent, _>(move |event| {
        let _ = starts.send(event.clone());
    });
    let _end_guard = harness.events().on::<RunEndEvent, _>(move |event| {
        let _ = ends.send(event.clone());
    });

    let run = harness
        .prompt_text("Hi", vec![])
        .await
        .expect("submit prompt");
    assert!(matches!(run.outcome, HarnessRunOutcome::Completed { .. }));
    let started = start_rx.try_recv().expect("run_start");
    let ended = end_rx.try_recv().expect("run_end");
    assert_eq!(started.lane, ended.lane);
    assert_eq!(started.run_id, run.run_id);
    assert_eq!(ended.run_id, run.run_id);
    assert_eq!(ended.outcome, RunEndOutcome::Completed);
    let saved = harness.get_result(&run.run_id).await.expect("read log");
    assert!(saved.is_some());
    println!("{} {} {}", ended.lane, ended.run_id, ended.outcome.as_str());
}
