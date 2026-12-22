// Sample legacy crypto for pqc-scan fixtures. Not for production use.
const crypto = require("crypto");

// ECDH key agreement (X25519)
const ecdh = crypto.createECDH("prime256v1");

// Diffie-Hellman key exchange
const dh = crypto.createDiffieHellman(2048);

// Weak hash + legacy cipher names
const h = crypto.createHash("md5");
const cipher = "DESede"; // 3DES
