// Inert fixture for the console models (BrokkAi/bifrost-packs#622) with
// bifrost.security.javascript.process-input-to-child-process-command.
// Nothing here runs; the functions only give the analyzer call shapes.
const childProcess = require("child_process");

// Positive: logged with a label, then run.
function runNamedCommand() {
  const command = process.argv[2];
  console.log("running", command);
  return childProcess.execSync(command);
}

// Positive: every modelled method and argument count from 0 to 8.
function listDirectory() {
  const dir = process.argv[2];
  console.info();
  console.debug(dir);
  console.warn("listing %s", dir);
  console.error("a", "b", "c", "d", "e", "f", "g", dir);
  return childProcess.execSync("ls -l " + dir);
}

// Near miss: logging is not a command sink.
function logOnly() {
  const command = process.argv[2];
  console.log("would run", command);
  return command.length;
}

// Near miss: a `console` parameter is not the global object; its call stays
// unknown instead of binding to the model.
function withLogger(console) {
  const command = process.argv[2];
  console.log(command);
  return command;
}

module.exports = { runNamedCommand, listDirectory, logOnly, withLogger };
