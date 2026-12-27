fn compute() -> i32 {
    4
}

// Positive: the first value is replaced before any read.
pub fn overwritten_before_read() -> i32 {
    let mut total = compute();
    total = 10;
    total
}

// Positive: the last write is never read.
pub fn never_read_after_write() {
    let mut count = 0;
    count += 1;
    count = compute();
}

// Near miss: every written value is read before it is replaced.
pub fn read_between_writes() -> i32 {
    let mut total = compute();
    let first = total;
    total = 10;
    first + total
}

// Near miss: a branch reads the value on one path and replaces it on the other.
pub fn read_on_some_path(flag: bool) -> i32 {
    let mut total = compute();
    if flag {
        return total;
    }
    total = 3;
    total
}

// Near miss: an underscore name marks a value kept on purpose, as in CodeQL's DiscardVariable.
pub fn discarded() {
    let _scratch = compute();
}

// Near miss: the guard is held until the end of the scope and never read (#770).
pub fn guarded(lock: &std::sync::Mutex<i32>) -> i32 {
    let _guard = lock.lock().unwrap();
    compute()
}

// Near miss: an underscore name stays out when its value is replaced.
pub fn discarded_then_replaced() {
    let mut _slot = compute();
    _slot = 3;
}

// Positive: an underscore inside or after a name does not mark it as discarded.
pub fn trailing_underscore() {
    let result_ = compute();
}
