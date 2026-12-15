// Inert fixture for bifrost.security.javascript.process-input-to-template-engine-source.
// Nothing here runs; the functions only give the analyzer call shapes.
const Handlebars = require("handlebars");
const { compile } = require("handlebars");

// Near miss: handlebars 4.7.10 has no known escape from its template sandbox,
// so the same calls are not reported in the fixed range.
function compileArgument() {
  const text = process.argv[2];
  return Handlebars.compile(text);
}

function precompileArgument() {
  const text = process.argv[2];
  return Handlebars.precompile(text, { strict: true });
}

function compileDestructured() {
  const text = process.argv[2];
  return compile(`<b>${text}</b>`);
}

module.exports = { compileArgument, precompileArgument, compileDestructured };
