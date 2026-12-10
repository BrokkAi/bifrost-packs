// The host after any userinfo is loopback or private, so none of these is reported.
fn main() {
    let user_localhost = "http://user@localhost:3000";
    let user_password_loopback = "http://u:p@127.0.0.1/";
    let at_in_userinfo = "http://evil.example@localhost/";
    let upper_localhost = "http://LOCALHOST:8080/status";
    let localhost_query = "http://localhost?probe=1";
    let loopback_top = "http://127.255.255.255:9/";
    let ten = "http://admin@10.0.0.1";
    let one_ninety_two = "http://192.168.0.255/path";
    let one_seventy_two = "http://172.16.0.1#frag";
    let one_seventy_two_top = "http://172.31.255.255";
    let ipv6_loopback = "http://user@[::1]:8080/";
    let ipv6_loopback_long = "http://[0:0:0:0:0:0:0:1]";
    let ipv6_unique_local = "http://[fd12:3456::1]:8080/";
    let ipv6_unique_local_upper = "http://[FC00::]/";
    let extra_slash_localhost = "http:////localhost:8080/";
    let trailing_dot_loopback = "http://127.0.0.1.:3000/";
    let trailing_dot_private = "http://10.0.0.1./";
    let _ = (user_localhost, user_password_loopback, at_in_userinfo, upper_localhost);
    let _ = (localhost_query, loopback_top, ten, one_ninety_two, one_seventy_two);
    let _ = (one_seventy_two_top, ipv6_loopback, ipv6_loopback_long);
    let _ = (ipv6_unique_local, ipv6_unique_local_upper, extra_slash_localhost);
    let port = 8080;
    let formatted_port = format!("http://localhost:{}", port);
    let named_port = format!("http://127.0.0.1:{port}/health");
    let suffix = 0;
    let mixed_port = format!("http://localhost:80{suffix}/");
    let trailing_space = "http://localhost:8080 ";
    let trailing_newline = "http://127.0.0.1\n";
    let _ = (trailing_dot_loopback, trailing_dot_private, formatted_port, named_port, mixed_port);
    let _ = (trailing_space, trailing_newline);
}
