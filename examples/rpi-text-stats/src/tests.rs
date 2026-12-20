use super::*;
use rpi_plugin_sdk::{callbacks::Step, take_step, StbStringRef};
use std::ptr::null_mut;

#[test]
fn count_unicode_without_exposing_context() {
    let args = json!({"text":"你好 rpi", "__rpi":{"sessionId":"example-session"}});
    let result = stats(&args.to_string()).unwrap();
    let parsed: Value = serde_json::from_str(&result).unwrap();
    assert_eq!(parsed["details"], json!({"bytes":10,"scalars":6,"lines":1}));
    assert!(!result.contains("example-session"));
}

#[test]
fn check_type_and_byte_limit() {
    assert!(stats("bad json").is_err());
    assert!(stats("{}").is_err());
    assert!(stats(r#"{"text":42}"#).is_err());
    assert!(stats(&json!({"text":"a".repeat(4096)}).to_string()).is_ok());
    assert!(stats(&json!({"text":"你".repeat(1366)}).to_string()).is_err());
}

#[test]
fn cancellation_is_per_call() {
    let start = |id: &str| {
        execute(
            StbStringRef::from_str(id),
            StbString::from_string(r#"{"text":"abc"}"#.into()),
            Some(free_string),
        )
    };
    let a = start("a");
    let b = start("b");
    cancel(a);
    cancel(a);
    assert!(matches!(
        take_step!(poll(a, None, null_mut())),
        Step::Err(_)
    ));
    assert!(matches!(
        take_step!(poll(b, None, null_mut())),
        Step::Done(_)
    ));
    destroy(a);
    destroy(b);
    assert!(CALLS.get(a).is_none() && CALLS.get(b).is_none());
}
