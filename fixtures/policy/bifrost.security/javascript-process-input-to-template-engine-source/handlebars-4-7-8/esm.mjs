// Inert fixture for bifrost.security.javascript.process-input-to-template-engine-source.
// Nothing here runs; the functions only give the analyzer call shapes.
import Handlebars from "handlebars";
import { precompile as pre } from "handlebars";

// Positive: default import.
export function compileDefault() {
  const text = process.argv[2];
  return Handlebars.compile(text);
}

// Positive: a named import under another name.
export function precompileRenamed() {
  const text = process.argv[2];
  return pre(text);
}
