// Inert fixture for bifrost.security.javascript.process-input-to-axios-undici-url.
import { request } from "undici";

// Positive: a named import.
export function download() {
  const target = process.argv[2];
  return request(target, { method: "GET" });
}
