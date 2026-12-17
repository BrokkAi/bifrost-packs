// Inert fixture for bifrost.security.javascript.process-input-to-axios-undici-url.
// Nothing here runs; the functions only give the analyzer call shapes.
const axios = require("axios");
const { get } = require("axios");

// Positive: the argument is the whole URL.
function download() {
  const target = process.argv[2];
  return axios.get(target);
}

// Positive: the argument is the host, and the call has a config.
function status() {
  const host = process.argv[2];
  return axios.head(`https://${host}/status`, { timeout: 5000 });
}

// Positive: a body and a config after the URL.
function upload() {
  const target = process.argv[2];
  return axios.post(target, { note: "ok" }, { timeout: 5000 });
}

// Positive: the 1.x form method.
function submit() {
  const target = process.argv[2];
  return axios.postForm(target, { note: "ok" });
}

// Positive: a path under a fixed origin; unencoded, it can still rewrite the
// path (../, ?, #), as in the fetch rule.
function user() {
  const id = process.argv[2];
  return axios.delete("https://api.example.test/users/" + id);
}

// Near miss: the argument is only the request body.
function note() {
  const text = process.argv[2];
  return axios.put("https://api.example.test/notes", { text });
}

// Near miss: the argument is only a query parameter in the config.
function search() {
  const q = process.argv[2];
  return axios.get("https://api.example.test/search", { params: { q } });
}

// Near miss: the argument only selects one of two fixed URLs.
function health() {
  const mode = process.argv[2];
  return axios.get(mode === "staging" ? "https://staging.example.test/health" : "https://example.test/health");
}

// Positive: request with a URL string.
function generic() {
  const target = process.argv[2];
  return axios.request(target, { method: "GET" });
}

// Positive: a destructured get.
function destructured() {
  const target = process.argv[2];
  return get(target);
}

// Near miss: request with a config object whose URL is fixed; the argument is
// only the body.
function configBody() {
  const text = process.argv[2];
  return axios.request({ url: "https://api.example.test/notes", method: "post", data: text });
}

module.exports = { download, status, upload, submit, user, note, search, health, generic, destructured, configBody };
