import hashlib
import os

CHUNK_SIZE = 8192  # 8KB chunks for memory efficiency

def generate_md5(file_path):
    """Generate MD5 hash of a file using chunks."""
    try:
        md5_hash = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()
    except Exception as e:
        print(f"Error hashing {file_path} (MD5): {e}")
        return None

def generate_sha256(file_path):
    """Generate SHA256 hash of a file using chunks."""
    try:
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except Exception as e:
        print(f"Error hashing {file_path} (SHA256): {e}")
        return None
