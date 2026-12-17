// Inert fixture for bifrost.security.javascript.process-input-to-template-engine-source.
// Nothing here runs; the functions only give the analyzer call shapes.
const fs = require("fs");
const Handlebars = require("handlebars");
const { compile } = require("handlebars");
const { compile: hbs } = require("handlebars");

// Positive: the argument is the template text.
function compileArgument() {
  const text = process.argv[2];
  return Handlebars.compile(text);
}

// Positive: a template built from the argument, with options.
function compileBuilt() {
  const name = process.argv[2];
  return Handlebars.compile("<p>" + name + "</p>", { strict: true });
}

// Positive: precompiled template text.
function precompileArgument() {
  const text = process.argv[2];
  return Handlebars.precompile(text);
}

// Positive: a destructured compile, with a template literal.
function compileDestructured() {
  const text = process.argv[2];
  return compile(`<b>${text}</b>`);
}

// Near miss: the argument is data passed to a fixed template.
function renderData() {
  const name = process.argv[2];
  return Handlebars.compile("<b>{{name}}</b>")({ name });
}

// Near miss: a template from a fixed file.
function compileFixedFile() {
  return Handlebars.compile(fs.readFileSync("views/page.hbs", "utf8"));
}

// Near miss: the argument only picks one of two literal templates.
function compileChoice() {
  const mode = process.argv[2];
  return Handlebars.compile(mode === "short" ? "{{a}}" : "{{a}} {{b}}");
}

// Not reported: an environment from Handlebars.create() is not modeled.
function compileInEnvironment() {
  const text = process.argv[2];
  return Handlebars.create().compile(text);
}

// Positive: a destructured alias.
function compileAliased() {
  const text = process.argv[2];
  return hbs(text);
}

// Not reported: a member read into a variable binds to no member; alone, this
// form leaves the run incomplete.
function compileHeld() {
  const text = process.argv[2];
  const compileFn = Handlebars.compile;
  return compileFn(text);
}

module.exports = {
  compileArgument, compileBuilt, precompileArgument, compileDestructured,
  renderData, compileFixedFile, compileChoice, compileInEnvironment,
  compileAliased, compileHeld,
};
