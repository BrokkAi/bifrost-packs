// Inert fixture for bifrost.security.javascript.process-input-to-lodash-template-source.
// Nothing here runs; the functions only give the analyzer call shapes.
import _ from "lodash";
import { template } from "lodash";
import { template as tpl } from "lodash";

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

// Positive: a named import under another name.
export function compileRenamed() {
  const text = process.argv[2];
  return tpl(text);
}
