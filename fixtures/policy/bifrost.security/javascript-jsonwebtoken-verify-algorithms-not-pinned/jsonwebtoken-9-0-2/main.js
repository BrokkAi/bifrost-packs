const jwt = require("jsonwebtoken");

// Near misses on 9.x: without a list the default follows the key type.
function noOptions(token, publicKey) {
  return jwt.verify(token, publicKey);
}

function optionsWithoutAlgorithms(token, publicKey) {
  return jwt.verify(token, publicKey, { issuer: "auth.example.test" });
}

function pinned(token, publicKey) {
  return jwt.verify(token, publicKey, { algorithms: ["RS256"] });
}

// Positive on every release: the list accepts unsigned tokens.
function allowsNone(token, publicKey) {
  return jwt.verify(token, publicKey, { algorithms: ["RS256", "none"] });
}

function allowsNoneWithCallback(token, publicKey, done) {
  jwt.verify(token, publicKey, { algorithms: ["none"] }, (err, payload) => done(err, payload));
}

// Near misses: "none" is filtered out, or a later spread may replace the list.
function filtersNone(token, publicKey, configured) {
  return jwt.verify(token, publicKey, { algorithms: configured.filter((a) => a !== "none") });
}

function spreadAfterNone(token, publicKey, safeOptions) {
  return jwt.verify(token, publicKey, { algorithms: ["none"], ...safeOptions });
}

function noneOnlyInCondition(token, publicKey, alg) {
  return jwt.verify(token, publicKey, { algorithms: [alg === "none" ? "RS256" : alg] });
}

function noneWithLiteralSecret(token) {
  return jwt.verify(token, "shared-secret", { algorithms: ["HS256", "none"] });
}

function noneWithEmptySecret(token) {
  return jwt.verify(token, "", { algorithms: ["none"] });
}

module.exports = {
  noOptions, optionsWithoutAlgorithms, pinned, allowsNone, allowsNoneWithCallback,
  filtersNone, spreadAfterNone, noneOnlyInCondition,
  noneWithLiteralSecret, noneWithEmptySecret,
};
