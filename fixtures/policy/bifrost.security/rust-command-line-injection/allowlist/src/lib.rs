use std::env;
use std::process::Command;

const ALLOWED_PROGRAMS: [&str; 2] = ["ls", "pwd"];

pub fn allowlisted_by_contains() -> Command {
    let raw = env::var("USER_CMD").unwrap();
    if ALLOWED_PROGRAMS.contains(&raw.as_str()) {
        return Command::new(&raw);
    }
    Command::new("true")
}

pub fn allowlisted_by_equality() -> Command {
    let raw = env::var("USER_CMD").unwrap();
    if raw == "ls" {
        return Command::new(&raw);
    }
    Command::new("true")
}

pub fn allowlisted_by_inequality() -> Command {
    let raw = env::var("USER_CMD").unwrap();
    if raw != "pwd" {
        return Command::new("true");
    }
    Command::new(&raw)
}

pub fn numeric_length_argument(cmd: &mut Command) -> &mut Command {
    let raw = env::var("USER_ARG").unwrap();
    let width: usize = raw.len();
    cmd.arg(width.to_string())
}
