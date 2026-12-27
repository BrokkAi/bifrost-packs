// Inert fixture for the console models (BrokkAi/bifrost-packs#622).
// Nothing here runs; the functions only give the analyzer call shapes.
const childProcess = require("child_process");

// Nine arguments: the models stop at eight, so this call has no model and
// the run stays inconclusive. The command still reaches the sink.
function runNamedCommand() {
  const command = process.argv[2];
  console.log("1", "2", "3", "4", "5", "6", "7", "8", command);
  return childProcess.execSync(command);
}

module.exports = { runNamedCommand };
