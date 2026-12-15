// Inert fixture for bifrost.security.javascript.process-input-to-template-engine-source.
// Nothing here runs; the functions only give the analyzer call shapes.
import Handlebars from "handlebars";

// Positive: default import.
export function compileDefault() {
  const text = process.argv[2];
  return Handlebars.compile(text);
}
