# Sample vulnerable code for pqc-scan fixtures. Not for production use.
import hashlib
import ssl

from cryptography.hazmat.primitives.asymmetric import rsa, ec
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

# RSA key generation, small-ish key
rsa_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

# ECDSA signing key
ec_key = ec.generate_private_key(ec.SECP256R1())  # ECDSA

# Ed25519 (EdDSA) signing key
ed_key = Ed25519PrivateKey.generate()

# Weak hashes
digest_md5 = hashlib.md5(b"data").hexdigest()
digest_sha1 = hashlib.sha1(b"data").hexdigest()

# Legacy TLS
ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1_1)
