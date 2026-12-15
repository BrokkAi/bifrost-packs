const jwt = require("jsonwebtoken");
const { verify } = require("jsonwebtoken");
const { verify: checkToken } = require("jsonwebtoken");

function noOptions(token, publicKey) {
  return jwt.verify(token, publicKey);
}

function optionsWithoutAlgorithms(token, publicKey) {
  return jwt.verify(token, publicKey, { issuer: "auth.example.test" });
}

function callbackOnly(token, secret, done) {
  jwt.verify(token, secret, (err, payload) => done(err, payload));
}

function allowsNone(token, publicKey) {
  return jwt.verify(token, publicKey, { algorithms: ["none", "RS256"] });
}

function destructured(token, publicKey) {
  return verify(token, publicKey);
}

function aliasWithEmptyOptions(token, publicKey) {
  return checkToken(token, publicKey, {});
}

function optionsAndCallback(token, publicKey, done) {
  jwt.verify(token, publicKey, { audience: "api" }, function (err, payload) {
    done(err, payload);
  });
}

function nestedAlgorithmsOnly(token, publicKey) {
  return jwt.verify(token, publicKey, { complete: true, header: { algorithms: ["RS256"] } });
}

function nullAlgorithms(token, publicKey) {
  return jwt.verify(token, publicKey, { algorithms: null });
}

// Near misses: the accepted algorithms are pinned.
function pinned(token, publicKey) {
  return jwt.verify(token, publicKey, { algorithms: ["RS256"] });
}

function pinnedWithCallback(token, secret, done) {
  jwt.verify(token, secret, { algorithms: ["HS256"], issuer: "auth.example.test" }, (err, p) => done(err, p));
}

function pinnedShorthand(token, publicKey) {
  const algorithms = ["ES256"];
  return jwt.verify(token, publicKey, { algorithms });
}

function pinnedQuotedKey(token, publicKey) {
  return jwt.verify(token, publicKey, { "algorithms": ["PS256"] });
}

// Not reported: the options are not an object literal in the call, or are
// spread from another object (see the README's known limits).
function optionsVariable(token, publicKey, options) {
  return jwt.verify(token, publicKey, options);
}

function optionsSpread(token, publicKey, base) {
  return jwt.verify(token, publicKey, { ...base, issuer: "auth.example.test" });
}

module.exports = {
  noOptions, optionsWithoutAlgorithms, callbackOnly, allowsNone, destructured,
  aliasWithEmptyOptions, optionsAndCallback, nestedAlgorithmsOnly, nullAlgorithms, pinned, pinnedWithCallback,
  pinnedShorthand, pinnedQuotedKey, optionsVariable, optionsSpread,
};
