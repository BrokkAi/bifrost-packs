// Inert fixture for bifrost.security.javascript.process-input-to-lodash-property-path.
// Nothing here runs; the functions only give the analyzer call shapes.
const set = require("lodash/set");

// Not covered: lodash/set is its own module, which no pack declares.
function setPerMethod(config) {
  const path = process.argv[2];
  return set(config, path, 1);
}

module.exports = { setPerMethod };
