# SHA-256로 생성한 대칭키를 사용해 AES CBC 모드로 암호화/복호화
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import hashlib
import base64
import os

SECRET = os.environ.get("DB_SECRET_KEY", "my_secret_password")
KEY = hashlib.sha256(SECRET.encode()).digest()  # 32바이트 AES 키

def encrypt_value(value: str) -> str:
    cipher = AES.new(KEY, AES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(value.encode(), AES.block_size))
    iv = base64.b64encode(cipher.iv).decode()
    ct = base64.b64encode(ct_bytes).decode()
    return f"{iv}:{ct}"

def decrypt_value(token: str) -> str:
    iv, ct = token.split(":")
    cipher = AES.new(KEY, AES.MODE_CBC, iv=base64.b64decode(iv))
    pt = unpad(cipher.decrypt(base64.b64decode(ct)), AES.block_size)
    return pt.decode() 