// Inert fixture for bifrost.security.javascript.process-input-to-axios-undici-url.
import axios from "axios";

// Positive: default import.
export function fetchFeed() {
  const target = process.argv[2];
  return axios.options(target);
}
