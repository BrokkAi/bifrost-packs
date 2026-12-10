use std::env;
use std::fs;
use std::io;

pub fn rejects_dot_dot_before_read() -> io::Result<Vec<u8>> {
    let raw = env::var("USER_PATH").unwrap();
    let p: &str = &raw;
    if p.contains("..") {
        return Err(io::Error::new(io::ErrorKind::InvalidInput, "parent reference"));
    }
    fs::read(p)
}

pub fn canonicalize_then_check_prefix() -> io::Result<Vec<u8>> {
    let raw = env::var("USER_PATH").unwrap();
    let base = std::path::Path::new("/srv/data");
    let canonical = base.join(&raw).canonicalize()?;
    if !canonical.starts_with(base) {
        return Err(io::Error::new(io::ErrorKind::PermissionDenied, "outside base"));
    }
    fs::read(canonical)
}
