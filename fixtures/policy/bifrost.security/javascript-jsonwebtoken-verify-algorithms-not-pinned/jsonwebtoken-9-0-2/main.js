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

module.exports = { noOptions, optionsWithoutAlgorithms, pinned, allowsNone, allowsNoneWithCallback };
