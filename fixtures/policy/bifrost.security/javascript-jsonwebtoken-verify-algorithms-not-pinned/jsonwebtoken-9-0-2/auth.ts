import * as jwt from "jsonwebtoken";

export function noOptions(token: string, publicKey: string) {
  return jwt.verify(token, publicKey);
}

export function allowsNone(token: string, publicKey: string) {
  return jwt.verify(token, publicKey, { algorithms: ["none"] });
}
