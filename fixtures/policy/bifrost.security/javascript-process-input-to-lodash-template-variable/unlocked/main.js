// Inert fixture for bifrost.security.javascript.process-input-to-lodash-template-variable.
// Nothing here runs; the functions only give the analyzer call shapes.
const _ = require("lodash");
const { template } = require("lodash");

// Positive: the argument is the template's variable name.
function variableArgument() {
  const name = process.argv[2];
  return _.template("<%= data.title %>", { variable: name });
}

// Positive: a variable name built from the argument, on a destructured template.
function variableBuilt() {
  const suffix = process.argv[2];
  return template("<%= d.title %>", { variable: "d" + suffix, sourceURL: "page.jst" });
}

// Near miss: a literal variable name; the argument is the sourceURL.
function sourceUrlArgument() {
  const url = process.argv[2];
  return _.template("<%= data.title %>", { variable: "data", sourceURL: url });
}

// Near miss: the argument is data for the compiled function, which lodash escapes.
function dataArgument() {
  const title = process.argv[2];
  return _.template("<%- data.title %>", { variable: "data" })({ title });
}

// Not examined: options held in a variable (bifrost-dev#17922).
function optionsVariable() {
  const name = process.argv[2];
  const options = { variable: name };
  return _.template("<%= x %>", options);
}

module.exports = { variableArgument, variableBuilt, sourceUrlArgument, dataArgument, optionsVariable };
