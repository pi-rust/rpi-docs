use rpi_agent::{stream_fn, AgentBuilder};
use rpi_ai::providers::faux::{FauxProvider, FauxScript};
use rpi_ai::Provider;
use tokio::sync::broadcast::error::TryRecvError;

#[tokio::main]
async fn main() {
    let provider = FauxProvider::new(FauxScript::new().with_text("Hello!"));
    let model = provider.default_model().clone();
    let agent = AgentBuilder::new()
        .model(model)
        .stream_fn(stream_fn(move |model, ctx, opts| {
            tokio::task::block_in_place(|| {
                tokio::runtime::Handle::current().block_on(provider.stream_simple(model, ctx, opts))
            })
        }))
        .build()
        .expect("build agent");

    let mut events = agent.subscribe();
    agent.prompt("Hi").await.expect("run prompt");
    loop {
        match events.try_recv() {
            Ok(event) => {
                println!("{}", event.type_tag());
                if event.is_terminal() {
                    break;
                }
            }
            Err(TryRecvError::Lagged(n)) => panic!("missed {n} events"),
            Err(err) => panic!("missing agent_end: {err}"),
        }
    }
}
