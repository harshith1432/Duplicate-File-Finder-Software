import os
import imagehash
from PIL import Image
from services.hash_generator import generate_sha256

def is_image(file_path):
    """Check if file is an image based on extension."""
    ext = file_path.lower().split('.')[-1]
    return ext in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']

def get_image_hash(file_path):
    """Generate perceptual hash for an image."""
    try:
        with Image.open(file_path) as img:
            return str(imagehash.phash(img))
    except Exception as e:
        print(f"Error generating image hash for {file_path}: {e}")
        return None

def detect_duplicates(files):
    """
    Core duplicate detection logic.
    Accepts a list of dictionaries: [{'id': 1, 'path': '...', 'size': 123}, ...]
    Returns a list of duplicate groups (lists of file IDs).
    """
    
    # Level 1: Quick Detection by Size
    # Files with unique sizes are definitely not duplicates
    size_groups = {}
    for f in files:
        if f['size'] not in size_groups:
            size_groups[f['size']] = []
        size_groups[f['size']].append(f)
        
    potential_duplicates = [group for group in size_groups.values() if len(group) > 1]
    
    final_duplicate_groups = []
    
    # Level 2: Hash Matching
    for group in potential_duplicates:
        hash_groups = {}
        for f in group:
            # First check if it's an image. If image, use image hashing for similar detection (Level 3)
            # Actually, per requirements: "Level 2: Hash Matching, Level 3: Content (Image) Comparison"
            
            # For exact duplicate detection, we rely on SHA256
            file_hash = generate_sha256(f['path'])
            if file_hash:
                if file_hash not in hash_groups:
                    hash_groups[file_hash] = []
                hash_groups[file_hash].append(f)
        
        # Exact groups
        for h, f_list in hash_groups.items():
            if len(f_list) > 1:
                final_duplicate_groups.append({
                    'hash': h,
                    'type': 'exact',
                    'files': [item['id'] for item in f_list]
                })

    # Optional Level 3: Similar Image Detection
    # If we want to detect similar images, we re-group the image files using perceptual hashing
    image_files = [f for f in files if is_image(f['path'])]
    if len(image_files) > 1:
        phash_groups = {}
        for f in image_files:
            ph = get_image_hash(f['path'])
            if ph:
                if ph not in phash_groups:
                    phash_groups[ph] = []
                phash_groups[ph].append(f)
                
        for h, f_list in phash_groups.items():
            if len(f_list) > 1:
                # Need to verify if they are already in an exact group to avoid duplicate groupings
                # For simplicity, we create groups marked as 'similar'
                final_duplicate_groups.append({
                    'hash': h,
                    'type': 'similar_image',
                    'files': [item['id'] for item in f_list]
                })

    return final_duplicate_groups
