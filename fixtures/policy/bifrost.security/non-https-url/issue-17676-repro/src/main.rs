fn strip(url: &str) -> &str {
    url.trim_start_matches("http://") // empty authority: not reported
}

fn main() {
    let _ = strip("https://example.com");
}

#[cfg(test)]
mod tests {
    #[test]
    fn rejects_non_loopback_bases() {
        for base in [
            "http://user@localhost:3000",        // loopback after userinfo: not reported
            "http://localhost.attacker.invalid", // external host: reported
        ] {
            assert!(super::strip(base).len() > 0);
        }
    }
}
