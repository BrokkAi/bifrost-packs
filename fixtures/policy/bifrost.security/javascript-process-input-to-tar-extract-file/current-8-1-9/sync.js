// Inert fixture: tar 8.x adds extractSync.
const tar = require("tar");

// Positive on 8.x: preservePaths on the sync form.
function extractSyncPreserving() {
  const archive = process.argv[2];
  return tar.extractSync({ file: archive, cwd: "out", preservePaths: true });
}

// Positive on 8.x: shorthand preservePaths.
function extractShorthandPreserving() {
  const file = process.argv[2];
  const preservePaths = true;
  return tar.x({ file, preservePaths });
}

module.exports = { extractSyncPreserving, extractShorthandPreserving };
