// Allocator is unstable: build with a nightly toolchain.
#![feature(allocator_api)]

use std::alloc::{Allocator, Layout, System};
use std::env;
use std::ptr::NonNull;

pub fn env_size_to_allocate() -> Option<NonNull<[u8]>> {
    let raw = env::var("USER_DATA").unwrap();
    let s: &str = &raw;
    let size: usize = s.parse::<usize>().unwrap();
    let layout = Layout::from_size_align(size, 8).unwrap();
    System.allocate(layout).ok()
}

pub unsafe fn env_size_to_grow(ptr: NonNull<u8>, old: Layout) -> Option<NonNull<[u8]>> {
    let raw = env::var("USER_DATA").unwrap();
    let s: &str = &raw;
    let size: usize = s.parse::<usize>().unwrap();
    let new = Layout::from_size_align(size, 8).unwrap();
    System.grow(ptr, old, new).ok()
}

pub fn constant_allocate() -> Option<NonNull<[u8]>> {
    let _unused = env::var("USER_DATA").unwrap();
    let layout = Layout::from_size_align(64, 8).unwrap();
    System.allocate(layout).ok()
}
