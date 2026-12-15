import * as jwt from "jsonwebtoken";
import { verify } from "jsonwebtoken";

export function namespaceImport(token: string, publicKey: string) {
  return jwt.verify(token, publicKey);
}

export function namedImport(token: string, secret: string) {
  return verify(token, secret, { ignoreExpiration: false });
}

export function pinned(token: string, publicKey: string) {
  return jwt.verify(token, publicKey, { algorithms: ["RS256"] });
}
