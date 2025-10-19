import hmac
import hashlib
import time
import secrets
import base64
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def verify_webhook_signature(payload: str, signature: str, secret: str) -> bool:
    """
    Verify webhook signature
    
    Args:
        payload: Webhook payload
        signature: Signature from header
        secret: Webhook secret
        
    Returns:
        True if signature is valid
    """
    try:
        expected_signature = hmac.new(
            secret.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected_signature, signature)
    except Exception:
        return False


def generate_nonce(length: int = 16) -> str:
    """
    Generate cryptographically secure nonce
    
    Args:
        length: Nonce length in bytes
        
    Returns:
        Random string
    """
    return secrets.token_hex(length)


def generate_timestamp() -> int:
    """
    Generate current timestamp
    
    Returns:
        Current time in seconds
    """
    return int(time.time())


def encrypt_sensitive_data(data: str, password: str, salt: Optional[bytes] = None) -> dict:
    """
    Encrypt sensitive data
    
    Args:
        data: Data to encrypt
        password: Encryption password
        salt: Salt for key derivation (optional)
        
    Returns:
        Dictionary with encrypted data and metadata
    """
    if salt is None:
        salt = secrets.token_bytes(16)
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    
    fernet = Fernet(key)
    encrypted_data = fernet.encrypt(data.encode())
    
    return {
        'data': base64.urlsafe_b64encode(encrypted_data).decode(),
        'salt': base64.urlsafe_b64encode(salt).decode(),
        'version': '1.0'
    }


def decrypt_sensitive_data(encrypted_data: dict, password: str) -> str:
    """
    Decrypt sensitive data
    
    Args:
        encrypted_data: Encrypted data dictionary
        password: Decryption password
        
    Returns:
        Decrypted data
    """
    salt = base64.urlsafe_b64decode(encrypted_data['salt'])
    data = base64.urlsafe_b64decode(encrypted_data['data'])
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    
    fernet = Fernet(key)
    decrypted_data = fernet.decrypt(data)
    
    return decrypted_data.decode()