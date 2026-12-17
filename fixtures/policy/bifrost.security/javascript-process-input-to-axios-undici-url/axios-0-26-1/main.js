// Inert fixture for bifrost.security.javascript.process-input-to-axios-undici-url.
// Nothing here runs; the functions only give the analyzer call shapes.
const axios = require("axios");

// Positive: a release before 0.27.0 binds to the 0.19.0 pack.
function download() {
  const target = process.argv[2];
  return axios.get(target, { timeout: 5000 });
}

// Positive: patch with a body.
function update() {
  const target = process.argv[2];
  return axios.patch(target, { state: "done" });
}

// Not reported: postForm does not exist before 0.27.0, so no member declares it.
function submit() {
  const target = process.argv[2];
  return axios.postForm(target, { note: "ok" });
}

module.exports = { download, update, submit };
