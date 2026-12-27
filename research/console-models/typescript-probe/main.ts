// TypeScript probe for the console models (BrokkAi/bifrost-packs#622).
// Nothing here runs; the functions only give the analyzer call shapes.
import * as childProcess from "child_process";

// Positive: the argument is the whole command.
function runNamedCommand() {
  const command = process.argv[2];
  console.log("running", command);
  return childProcess.execSync(command);
}

// Positive: the argument is concatenated into a shell command line.
function listDirectory() {
  const dir = process.argv[2];
  console.log(dir);
  return childProcess.execSync("ls -l " + dir);
}

// Positive: a template literal builds the command line.
function archive() {
  const name = process.argv[3];
  console.log();
  console.log("a", "b", name, 4);
  return childProcess.execSync(`tar czf /tmp/backup.tgz ${name}`);
}

// Near miss: a constant command; the argument is only compared.
function status() {
  const verbose = process.argv[2];
  return verbose === "-v" ? childProcess.execSync("git status") : "";
}

export { runNamedCommand, listDirectory, archive, status };
