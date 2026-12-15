// Inert fixture for bifrost.security.javascript.process-input-to-lodash-template-source.
// Nothing here runs; the functions only give the analyzer call shapes.
const template = require("lodash/template");

// Not covered: lodash/template is its own module, which no pack declares.
function compilePerMethod() {
  const text = process.argv[2];
  return template(text);
}

module.exports = { compilePerMethod };
