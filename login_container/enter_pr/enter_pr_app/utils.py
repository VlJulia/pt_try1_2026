import hashlib
import os
from uuid import UUID


def validate_uuid(uuid):
    try:
        user_uuid = UUID(uuid, version=4)
        return True
    except ValueError:
        return False


def log_hash_token(token):
    if token is None:
        return "unknown"
    secret_key = os.getenv("SECRET_KEY")
    if secret_key is None:
        return "unknown"
    return hashlib.sha256(secret_key.encode() + token.encode()).hexdigest()[:10]