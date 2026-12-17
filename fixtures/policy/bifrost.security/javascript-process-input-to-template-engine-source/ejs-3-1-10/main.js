// Inert fixture for bifrost.security.javascript.process-input-to-template-engine-source.
// Nothing here runs; the functions only give the analyzer call shapes.
const path = require("path");
const ejs = require("ejs");
const { render } = require("ejs");
const { compile: toTemplate } = require("ejs");

// Positive: the argument is the template text.
function renderArgument() {
  const text = process.argv[2];
  return ejs.render(text);
}

// Positive: template text with data.
function renderWithData() {
  const text = process.argv[2];
  return ejs.render(text, { user: "guest" });
}

// Positive: template text with data and options.
function renderWithOptions() {
  const text = process.argv[2];
  return ejs.render(text, {}, { rmWhitespace: true });
}

// Positive: compile a template built from the argument.
function compileBuilt() {
  const name = process.argv[2];
  return ejs.compile("<h1>" + name + "</h1>", { client: false });
}

// Positive: a destructured render, with a template literal.
function renderDestructured() {
  const name = process.argv[2];
  return render(`<p>${name}</p>`);
}

// Near miss: the argument is data passed to a fixed template.
function renderData() {
  const q = process.argv[2];
  return ejs.render("<p><%= q %></p>", { q });
}

// Near miss: a fixed template file rendered with the argument as data.
function renderFixedFile(done) {
  const q = process.argv[2];
  return ejs.renderFile(path.join(__dirname, "views/page.ejs"), { q }, done);
}

// Positive: a destructured alias.
function compileAliased() {
  const text = process.argv[2];
  return toTemplate(text);
}

module.exports = {
  renderArgument, renderWithData, renderWithOptions, compileBuilt,
  renderDestructured, renderData, renderFixedFile, compileAliased,
};
