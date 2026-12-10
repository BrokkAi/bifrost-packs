use std::alloc::{self, Layout};
use std::env;

extern "C" {
    // Unmodeled external code between the source and the sink.
    fn scale_request(size: usize) -> usize;
}

pub unsafe fn env_size_through_unmodeled_call() -> *mut u8 {
    let raw = env::var("USER_DATA").unwrap();
    let s: &str = &raw;
    let size: usize = s.parse::<usize>().unwrap();
    let scaled: usize = scale_request(size);
    let layout = Layout::from_size_align_unchecked(scaled, 8);
    alloc::alloc(layout)
}
