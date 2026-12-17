// Inert fixture for bifrost.security.javascript.process-input-to-axios-undici-url.
// Nothing here runs; the functions only give the analyzer call shapes.
const undici = require("undici");
const { request, fetch } = require("undici");
const { request: send, pipeline } = require("undici");

// Positive: a module method.
function download() {
  const target = process.argv[2];
  return undici.request(target);
}

// Positive: a destructured request with options.
function upload() {
  const target = process.argv[2];
  return request(target, { method: "POST", body: "ok" });
}

// Positive: a destructured fetch.
function feed() {
  const host = process.argv[2];
  return fetch("https://" + host + "/feed.json");
}

// Positive: stream with a factory.
function mirror() {
  const target = process.argv[2];
  return undici.stream(target, { method: "GET" }, () => null);
}

// Near miss: the argument is only a query value in the options.
function search() {
  const q = process.argv[2];
  return request("https://api.example.test/search", { query: { q } });
}

// Positive: an aliased import.
function aliased() {
  const target = process.argv[2];
  return send(target);
}

// Positive: stream with a factory and no options.
function mirrorShort() {
  const target = process.argv[2];
  return undici.stream(target, () => null);
}

// Positive: pipeline with a handler and no options.
function piped() {
  const target = process.argv[2];
  return pipeline(target, ({ body }) => body);
}

module.exports = { download, upload, feed, mirror, search, aliased, mirrorShort, piped };
