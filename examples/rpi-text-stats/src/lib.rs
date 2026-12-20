use rpi_plugin_sdk::{
    callbacks::free_string, handles::ToolHandles, StableToolSchema, StbString, StepHandle,
    StepResult, ToolPartialCb,
};
use serde_json::{json, Value};
use std::{ffi::c_void, sync::atomic::Ordering};

const LIMIT: usize = 4096;
static CALLS: ToolHandles<Result<String, &'static str>> = ToolHandles::new();

fn stats(input: &str) -> Result<String, &'static str> {
    let args: Value = serde_json::from_str(input).map_err(|_| "invalid JSON")?;
    let text = args["text"].as_str().ok_or("text must be a string")?;
    if text.len() > LIMIT {
        return Err("text exceeds 4096 UTF-8 bytes");
    }
    let bytes = text.len();
    let scalars = text.chars().count();
    let lines = text.lines().count();
    let summary = format!("bytes={bytes}, scalars={scalars}, lines={lines}");
    Ok(json!({
        "content": [{"type": "text", "text": summary}],
        "details": {"bytes": bytes, "scalars": scalars, "lines": lines}
    })
    .to_string())
}

rpi_plugin_sdk::execute_handler! {
    fn execute(_call_id, params) {
        CALLS.insert(stats(&params.to_string_lossy()))
    }
}

extern "C" fn poll(handle: StepHandle, _: Option<ToolPartialCb>, _: *mut c_void) -> StepResult {
    let error = |reason: &str| StepResult::err(StbString::from_string(reason.into()));
    rpi_plugin_sdk::guard(|| {
        let Some(call) = CALLS.get(handle) else {
            return error("invalid handle");
        };
        if call.cancelled.load(Ordering::Acquire) {
            return error("cancelled");
        }
        let result = call.lock().clone();
        match result {
            Ok(body) => StepResult::done(StbString::from_string(body)),
            Err(reason) => error(reason),
        }
    })
    .unwrap_or_else(|_| error("poll failed"))
}

extern "C" fn cancel(handle: StepHandle) {
    rpi_plugin_sdk::guard_or((), || CALLS.cancel(handle));
}

extern "C" fn destroy(handle: StepHandle) {
    rpi_plugin_sdk::guard_or((), || drop(CALLS.remove(handle)));
}

// #region registration
rpi_plugin_sdk::export_plugin!(|api| {
    use rpi_plugin_sdk::StbStringRef;

    if let Some(declare) = api.declare {
        let status = declare(StbStringRef::from_str(r#"{"priority":60}"#));
        if status != 0 {
            return status;
        }
    }
    let Some(register) = api.register_tool else {
        return 1;
    };
    let schema = StableToolSchema {
        name: StbString::from_string("text_stats".into()),
        description: StbString::from_string(
            "Count UTF-8 bytes, Unicode scalar values and lines in supplied text. No file access.".into(),
        ),
        parameters: StbString::from_string(json!({
            "type": "object",
            "properties": {"text": {"type": "string", "description": "At most 4096 UTF-8 bytes"}},
            "required": ["text"],
            "additionalProperties": false
        }).to_string()),
    };
    let status = register(&schema, execute, poll, cancel, destroy, free_string);
    if status != 0 {
        return status;
    }
    let Some(prompt) = api.register_tool_prompt else {
        return 0;
    };
    prompt(
        StbStringRef::from_str("text_stats"),
        StbStringRef::from_str(r#"{"promptSnippet":"Count bytes, Unicode scalars and lines"}"#),
    )
});
// #endregion registration

#[cfg(test)]
mod tests;
