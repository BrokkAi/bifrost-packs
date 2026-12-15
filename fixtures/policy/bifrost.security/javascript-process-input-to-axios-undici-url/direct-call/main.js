// Inert fixture for bifrost.security.javascript.process-input-to-axios-undici-url.
// Nothing here runs; the functions only give the analyzer call shapes.
const axios = require("axios");

// Known miss: calling the module itself binds to no model (bifrost-dev#14203).
function direct() {
  const target = process.argv[2];
  return axios(target);
}

// Known miss: the same file calls axios(...), so this method call does not
// bind either.
function download() {
  const target = process.argv[2];
  return axios.get(target);
}

// Known miss: an instance from axios.create(); this is the baseURL form of
// CVE-2025-27152.
function viaInstance() {
  const path = process.argv[2];
  const api = axios.create({ baseURL: "https://api.example.test" });
  return api.get(path);
}

module.exports = { direct, download, viaInstance };
