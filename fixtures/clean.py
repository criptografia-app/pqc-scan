# Sample modern symmetric-only code: no heuristic findings expected.
import hashlib
import secrets

digest = hashlib.sha256(b"data").hexdigest()
token = secrets.token_bytes(32)
print(digest, len(token))
