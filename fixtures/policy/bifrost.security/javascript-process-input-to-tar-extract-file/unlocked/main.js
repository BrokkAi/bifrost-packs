// Inert fixture for bifrost.security.javascript.process-input-to-tar-extract-file.
// Nothing here runs; the functions only give the analyzer call shapes.
const tar = require("tar");
const { x, extract: unpack } = require("tar");

// Positive on 3.0.0 to 7.x: the argument names the archive.
function extractArgument() {
  const archive = process.argv[2];
  return tar.x({ file: archive, cwd: "out" });
}

// Positive on every release: preservePaths keeps absolute and .. paths.
function extractPreservingPaths() {
  const archive = process.argv[2];
  return x({ file: archive, cwd: "out", preservePaths: true }, ["site"]);
}

// Positive on 3.0.0 to 7.x: a path built from the argument, through a
// destructured alias.
function extractBuilt() {
  const name = process.argv[2];
  return unpack({ file: "uploads/" + name, cwd: "out" }, ["site"]);
}

// Positive on every release: the P alias of preservePaths.
function extractAlias() {
  const archive = process.argv[2];
  return tar.extract({ file: `${archive}.tgz`, P: true });
}

// Near miss: the argument is the destination, not the archive.
function extractInto() {
  const dir = process.argv[2];
  return tar.x({ file: "bundle.tgz", cwd: dir });
}

// Near miss on 8.x (positive on 3.0.0 to 7.x): preservePaths is false.
function extractNotPreserving() {
  const archive = process.argv[2];
  return tar.x({ file: archive, cwd: "out", preservePaths: false });
}

// Positive on 3.0.0 to 7.x: shorthand file property.
function extractShorthand() {
  const file = process.argv[2];
  return tar.x({ file, cwd: "out" });
}

// Not examined: options held in a variable (bifrost-dev#17922).
function extractOptionsVariable() {
  const archive = process.argv[2];
  const options = { file: archive, cwd: "out" };
  return tar.x(options);
}

module.exports = {
  extractArgument, extractPreservingPaths, extractBuilt, extractAlias,
  extractInto, extractNotPreserving, extractShorthand, extractOptionsVariable,
};
