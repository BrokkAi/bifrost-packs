use std::alloc::{self, Layout};
use std::env;

const MAX_ALLOC: usize = 1 << 20;

// CodeQL's barrier: an upper-bound check before the allocation. The rule
// cannot express a comparison guard, so this is a known false positive.
pub unsafe fn bounded_env_size_to_alloc() -> *mut u8 {
    let raw = env::var("USER_DATA").unwrap();
    let s: &str = &raw;
    let size: usize = s.parse::<usize>().unwrap();
    if size < MAX_ALLOC {
        let layout = Layout::from_size_align_unchecked(size, 8);
        alloc::alloc(layout)
    } else {
        core::ptr::null_mut()
    }
}
