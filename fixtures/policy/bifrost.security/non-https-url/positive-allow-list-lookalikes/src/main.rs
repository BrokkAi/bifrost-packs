// Each literal names an external host, or a host the allow-list does not
// recognize, so every literal here is reported.
fn main() {
    let localhost_userinfo = "http://localhost@evil.example/";
    let localhost_password = "http://localhost:pw@evil.example/";
    let localhost_port_userinfo = "http://localhost:80@evil.example/";
    let backslash_ends_authority = "http://evil.example\\@localhost/";
    let localhost_subdomain = "http://localhost.attacker.invalid";
    let ten_label = "http://10.evil.example/";
    let loopback_label = "http://127.0.0.1.evil.example/";
    let private_userinfo = "http://192.168.1.1@evil.example/";
    let octet_out_of_range = "http://127.999.0.1/";
    let outside_172_range = "http://172.32.0.1/";
    let short_first_hextet = "http://[fc::1]/";
    let extra_slash_host = "http:///evil.example/path";
    let backslash_host = "http://\\evil.example/";
    let placeholder_userinfo = format!("http://localhost:{}@evil.example/", "pw");
    let braced_userinfo = "http:///localhost:{pw@evil.example}/";
    let _ = (localhost_userinfo, localhost_password, localhost_port_userinfo);
    let _ = (backslash_ends_authority, localhost_subdomain, ten_label, loopback_label);
    let _ = (private_userinfo, octet_out_of_range, outside_172_range, short_first_hextet);
    let _ = (extra_slash_host, backslash_host, placeholder_userinfo, braced_userinfo);
}
