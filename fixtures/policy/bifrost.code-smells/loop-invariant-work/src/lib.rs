use std::collections::BTreeMap;
use std::fs;
use std::io::BufRead;

pub fn repeated(rows: &[String], text: &str, bytes: &[u8], config: &BTreeMap<String, u32>) {
    for row in rows {
        show(row, serde_json::from_str::<u32>("{}"));
        show(row, serde_json::from_str::<u32>(text));
        show(row, serde_json::from_slice::<u32>(&bytes));
        show(row, toml::from_str::<u32>(text));
        show(row, bincode::deserialize::<u32>(bytes));
        show(row, serde_json::to_string(config));
        show(row, serde_json::to_vec(&config));
        show(row, bincode::serialize(&config));
        show(row, fs::read_to_string("defaults.json"));
        show(row, std::fs::read(&text));
    }
}

pub fn returned_block(rows: &[String], text: &str) -> usize {
    return {
        for row in rows {
            // Takes no `&mut ` borrow.
            show("&mut row", serde_json::from_str::<u32>(text));
        }
        rows.len()
    };
}

// Near misses from here on.
pub fn iterable(text: &str) {
    for row in serde_json::from_str::<Vec<u32>>(text).unwrap() {
        show("row", Some(row));
    }
}

pub fn per_item(rows: &[String]) {
    for row in rows {
        let trimmed = row.trim();
        show(row, serde_json::from_str::<u32>(trimmed));
        show(row, serde_json::to_string(&row));
        show(row, fs::read_to_string(row));
    }
}

pub fn popped(mut queue: Vec<String>) {
    while let Some(row) = queue.pop() {
        show("row", serde_json::from_str::<u32>(&row));
    }
}

pub fn reused_buffer(mut reader: impl BufRead) {
    let mut line = String::new();
    while reader.read_line(&mut line).unwrap() > 0 {
        show("line", serde_json::from_str::<u32>(&line));
        line.clear();
    }
}

pub fn accumulated(chunks: &[String]) {
    let mut text = String::new();
    for chunk in chunks {
        text.push_str(chunk);
        show(chunk, serde_json::from_str::<u32>(&text));
    }
}

pub fn grown(rows: &[String]) {
    let mut seen = Vec::new();
    for row in rows {
        seen.push(row);
        show(row, serde_json::to_string(&seen));
    }
}

pub fn advanced(rows: &[String], mut state: BTreeMap<String, u32>) {
    for row in rows {
        step(&mut state, row);
        show(row, serde_json::to_string(&state));
    }
}

pub fn first_match(rows: &[String], text: &str) -> Option<u32> {
    for row in rows {
        if row.is_empty() {
            return serde_json::from_str(text).ok();
        }
    }
    None
}

pub fn poll(path: &str) {
    loop {
        show("poll", fs::read_to_string(path));
    }
}

fn step(state: &mut BTreeMap<String, u32>, row: &str) {
    state.insert(row.to_string(), 1);
}

fn show<T, U>(_left: T, _right: U) {}

fn grows_itself(rows: &[u32], mut out: Vec<String>) {
    for _row in rows {
        out.push(serde_json::to_string(&out).unwrap());
    }
}

fn parses_on_the_way_out(rows: &[u32], text: &str) -> u32 {
    for _row in rows {
        return {
            for _ in 0..3 {
                tick();
            }
            serde_json::from_str::<u32>(text).unwrap()
        };
    }
    0
}

struct Pair {
    kind: u32,
    body: String,
}

// Near misses: a destructuring assignment sets the input.
fn destructured(rows: Vec<(u32, String)>, pairs: Vec<Pair>) {
    let mut kind = 0;
    let mut body = String::new();
    for row in rows {
        (kind, body) = row;
        show(kind, serde_json::from_str::<u32>(&body));
        show(kind, serde_json::to_string(&body));
        show(kind, fs::read_to_string(&body));
    }
    for pair in pairs {
        Pair { kind, body } = pair;
        show(kind, serde_json::from_str::<u32>(&body));
    }
}

// Reported: the loop destructures other names.
fn beside_destructuring(rows: Vec<(u32, String)>, text: &str, config: &u32) {
    let mut kind = 0;
    let mut body = String::new();
    for row in rows {
        (kind, body) = row;
        show(kind, serde_json::from_str::<u32>(text));
        show(kind, serde_json::to_string(&config));
        show(&body, fs::read_to_string(text));
    }
}
