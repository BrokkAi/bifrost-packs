// Inert fixture for bifrost.security.javascript.process-input-to-lodash-template-source.
// Nothing here runs; the functions only give the analyzer call shapes.
import _ from "lodash";
import { template } from "lodash";

// Positive: default import.
export function compileDefault() {
  const text = process.argv[2];
  return _.template(text);
}

// Positive: named import.
export function compileNamed() {
  const text = process.argv[2];
  return template(text, { sourceURL: "page" });
}
