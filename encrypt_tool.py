#!/usr/bin/env python3
import os
import sys
import json
import hashlib
import secrets
import base64
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
import argparse

ALGORITHM = "aes-256-gcm"

def get_key(password: str) -> bytes:
    return hashlib.sha256(password.encode()).digest()

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def encrypt(code: str, password: str) -> dict:
    key = get_key(password)
    iv = secrets.token_bytes(16)
    
    cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
    encrypted_data, tag = cipher.encrypt_and_digest(code.encode('utf-8'))
    
    return {
        "iv": base64.b64encode(iv).decode('utf-8'),
        "data": base64.b64encode(encrypted_data).decode('utf-8'),
        "tag": base64.b64encode(tag).decode('utf-8'),
        "hash": sha256(encrypted_data)
    }

def build_output(payload: dict) -> str:
    return f'''#!/usr/bin/env python3
import sys
import json
import hashlib
import base64
from Crypto.Cipher import AES

payload = {json.dumps(payload, indent=2)}

def get_key(password: str) -> bytes:
    return hashlib.sha256(password.encode()).digest()

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def decrypt(password: str) -> str:
    if sha256(base64.b64decode(payload["data"])) != payload["hash"]:
        raise Exception("File corrupted or modified")
    
    key = get_key(password)
    iv = base64.b64decode(payload["iv"])
    tag = base64.b64decode(payload["tag"])
    encrypted_data = base64.b64decode(payload["data"])
    
    cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
    decrypted_data = cipher.decrypt_and_verify(encrypted_data, tag)
    return decrypted_data.decode('utf-8')

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python <thisfile>.enc.py <password>")
        sys.exit(1)
    
    password = sys.argv[1]
    
    try:
        code = decrypt(password)
        exec(code, {{"__name__": "__main__"}})
        print("\\n✅ Decrypted and executed by DBMOD1 Development\\nAuthor: TheQarden")
    except Exception as e:
        print("❌ Wrong password or file broken")
        sys.exit(1)
'''

def main():
    print("\n🔐 Python Encrypt Tool by DBMOD1 Development\nAuthor: TheQarden\n")
    
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("Enter file path (.py): ").strip()
    
    password = input("Enter password: ").strip()
    
    if not os.path.exists(file_path):
        print("❌ File not found")
        return
    
    if not file_path.endswith(".py"):
        print("❌ Only .py files allowed")
        return
    
    with open(file_path, 'r', encoding='utf-8') as f:
        code = f.read()
    
    encrypted = encrypt(code, password)
    
    dir_name = os.path.dirname(file_path)
    base_name = os.path.basename(file_path)
    name_without_ext = base_name[:-3]
    out_path = os.path.join(dir_name, f"{name_without_ext}.enc.py")
    
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(build_output(encrypted))
    
    if sys.platform != "win32":
        os.chmod(out_path, 0o755)
    
    print(f"\n✅ Done!")
    print(f"📁 Output: {out_path}")
    print("🏷️  Encrypted by DBMOD1 Development\nAuthor: TheQarden")

if __name__ == "__main__":
    main()