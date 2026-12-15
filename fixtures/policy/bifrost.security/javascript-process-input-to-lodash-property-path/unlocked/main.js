// Inert fixture for bifrost.security.javascript.process-input-to-lodash-property-path.
// Nothing here runs; the functions only give the analyzer call shapes.
const _ = require("lodash");
const { setWith } = require("lodash");

// Positive: the argument is the path.
function setOption(config) {
  const path = process.argv[2];
  const value = process.argv[3];
  return _.set(config, path, value);
}

// Positive: a path built from the argument.
function setNested(config) {
  const key = process.argv[2];
  return _.update(config, "options." + key, () => true);
}

// Positive: destructured setter.
function setCustom(config) {
  const path = process.argv[2];
  return setWith(config, path, 1, Object);
}

// Not reported: no model carries taint through String.prototype.split.
function setSegments(config) {
  const path = process.argv[2];
  return _.setWith(config, path.split("."), 1, Object);
}

// Not reported: no sink for zipObjectDeep, whose props are an array of paths;
// the engine doesn't carry taint into an array literal's elements.
function zipFlags() {
  const flag = process.argv[2];
  return _.zipObjectDeep([flag], [true]);
}

// Positive: setWith without a customizer.
function setPlain(config) {
  const path = process.argv[2];
  return _.setWith(config, path, true);
}

// Positive: updateWith with a template literal path.
function updateCounter(config) {
  const name = process.argv[2];
  return _.updateWith(config, `counters.${name}`, (n) => (n || 0) + 1, Object);
}

// Near miss: only the value is untrusted; the path is a literal.
function setPort(config) {
  const port = process.argv[2];
  return _.set(config, "server.port", Number(port));
}

// Near miss: the argument only picks one of two literal paths.
function setMode(config) {
  const mode = process.argv[2];
  return _.set(config, mode === "dev" ? "env.dev" : "env.prod", true);
}

module.exports = { setOption, setNested, setCustom, setSegments, zipFlags, setPlain, updateCounter, setPort, setMode };
