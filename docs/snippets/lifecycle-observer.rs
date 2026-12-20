use rpi_plugin_sdk::{EventTag, StablePluginEvent, EVENT_HANDLER_CONTINUE};
use std::ffi::c_void;

extern "C" fn observe(_event: StablePluginEvent, _context: *mut c_void) -> i32 {
    // RPI_EVENT_LOG records the invocation. Keep payloads private.
    EVENT_HANDLER_CONTINUE
}

rpi_plugin_sdk::export_plugin!(|api| {
    let Some(register) = api.register_event_handler else {
        return -1;
    };
    for tag in [
        EventTag::BeforeTuiStart,
        EventTag::SessionStart,
        EventTag::AgentStart,
        EventTag::TurnStart,
        EventTag::ToolExecutionEnd,
        EventTag::TurnEndPayload,
        EventTag::AgentEnd,
        EventTag::AgentSettled,
        EventTag::SessionShutdown,
    ] {
        let status = register(tag, observe, std::ptr::null_mut());
        if status != 0 {
            return status;
        }
    }
    0
});
