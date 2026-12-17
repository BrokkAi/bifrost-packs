fn sink_u32(_value: u32) {}

// Only the Err payload is sensitive, and unwrap_or discards it. The precise
// CodeQL row reads Result::Ok(0) only, so this is clean. The pack reads the
// whole receiver (see README), so this records the resulting over-report.
pub fn err_only_unwrap_or_is_clean(password_code: u32) {
    let failed: Result<u32, u32> = Err(password_code);
    let value: u32 = failed.unwrap_or(0);
    sink_u32(value);
}
