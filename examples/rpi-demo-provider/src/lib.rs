use rpi_ai::providers::faux::{
    faux_assistant_message, FauxBlock, FauxProvider, FauxScript, FauxStep,
};
use rpi_ai::{Api, Content, Message, Model, Provider, SimpleStreamOptions, StopReason};
use serde_json::json;
use std::sync::Arc;

const ID: &str = "docs-demo";
const BASE: &str = "http://127.0.0.1:1";

fn factory(_: &Model, _: &SimpleStreamOptions) -> Arc<dyn Provider> {
    let script = FauxScript::new();
    script.set_responses(vec![FauxStep::factory(|ctx| match ctx.messages.last() {
        Some(Message::ToolResult(result)) => {
            let text = match result.content.first() {
                Some(Content::Text(t)) if !result.is_error => t.text.as_str(),
                _ => "Tool failed. Check the tool_execution_end event.",
            };
            faux_assistant_message(text, StopReason::Stop)
        }
        Some(Message::User(_)) if ctx.tools.iter().any(|t| t.name == "text_stats") => {
            let call = FauxBlock::tool_call("text_stats", json!({"text":"你好 rpi"}));
            faux_assistant_message(vec![call], StopReason::ToolUse)
        }
        _ => faux_assistant_message("Demo ready", StopReason::Stop),
    })]);
    FauxProvider::new(script)
}

rpi_plugin_sdk::export_provider!(
    ID,
    BASE,
    "faux",
    json!({
        "id": ID,
        "requiresAuth": false,
        "models": [Model::new("demo", "Docs Demo", Api::Faux, ID, BASE)]
    }),
    factory
);
