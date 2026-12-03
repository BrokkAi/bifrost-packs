// A literal with an empty authority names no host, so none of these is reported.
fn strip(url: &str) -> &str {
    url.trim_start_matches("http://")
}

fn split(url: &str) -> Option<&str> {
    url.strip_prefix("http://")
}

fn is_plain_http(url: &str) -> bool {
    url.starts_with("http://")
}

fn main() {
    let empty_host_path = "http:///index.html";
    let empty_host_query = "http://?q=1";
    let empty_host_fragment = "http://#top";
    let _ = (strip("https://a"), split("https://b"), is_plain_http("https://c"));
    let _ = (empty_host_path, empty_host_query, empty_host_fragment);
}
