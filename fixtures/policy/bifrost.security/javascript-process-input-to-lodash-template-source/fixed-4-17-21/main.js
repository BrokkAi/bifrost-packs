// Inert fixture for bifrost.security.javascript.process-input-to-lodash-template-source.
// Nothing here runs; the functions only give the analyzer call shapes.
const fs = require("fs");
const _ = require("lodash");
const { template } = require("lodash");

// Positive: the argument is the template text.
function compileArgument() {
  const text = process.argv[2];
  return _.template(text);
}

// Positive: a template built from the argument, with options.
function compileBuilt() {
  const name = process.argv[2];
  return _.template("<p>" + name + "</p>", { variable: "data" });
}

// Not reported: a template read from a file the argument names. The fs
// summaries carry no taint from a path to the file's content.
function compileFile() {
  const file = process.argv[2];
  return _.template(fs.readFileSync(file, "utf8"))({});
}

// Positive: a destructured template, with a template literal.
function compileDestructured() {
  const text = process.argv[2];
  return template(`<b>${text}</b>`);
}

// Near miss: the argument is data passed to a fixed template.
function renderData() {
  const name = process.argv[2];
  return _.template("<p><%- name %></p>")({ name });
}

// Near miss: a template from a fixed file.
function compileFixedFile() {
  return _.template(fs.readFileSync("views/page.html", "utf8"));
}

// Near miss: the argument only picks one of two fixed templates.
function compileChoice() {
  const mode = process.argv[2];
  return _.template(mode === "short" ? "<%= a %>" : "<%= a %> <%= b %>");
}

module.exports = {
  compileArgument, compileBuilt, compileFile, compileDestructured,
  renderData, compileFixedFile, compileChoice,
};
