"""Thin wrapper around security.encrypt/decrypt so services never handle raw blobs."""
from ..security import encrypt_credentials, decrypt_credentials
def store(creds: dict) -> str: return encrypt_credentials(creds)
def load(blob: str) -> dict: return decrypt_credentials(blob)
