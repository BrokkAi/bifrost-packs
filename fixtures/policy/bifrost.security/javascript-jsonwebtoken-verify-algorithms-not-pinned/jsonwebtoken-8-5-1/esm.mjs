import jwt from "jsonwebtoken";
import { verify as check } from "jsonwebtoken";

export function defaultImport(token, publicKey) {
  return jwt.verify(token, publicKey);
}

export function namedAlias(token, publicKey) {
  return check(token, publicKey, { algorithms: ["RS256"] });
}
