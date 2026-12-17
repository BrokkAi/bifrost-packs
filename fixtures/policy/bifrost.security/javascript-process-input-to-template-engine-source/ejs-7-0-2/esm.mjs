// Inert fixture for bifrost.security.javascript.process-input-to-template-engine-source.
// Nothing here runs; the functions only give the analyzer call shapes.
import ejs from "ejs";

// Positive: default import (ejs 4 and later publish ESM).
export function renderDefault() {
  const text = process.argv[2];
  return ejs.render(text, {});
}

// Positive: compile through the default import.
export function compileDefault() {
  const text = process.argv[2];
  return ejs.compile(text);
}

// Near miss: the argument is data.
export function renderData() {
  const q = process.argv[2];
  return ejs.render("<%= q %>", { q });
}
