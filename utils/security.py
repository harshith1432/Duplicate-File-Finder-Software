import os

def is_safe_path(base_dir, target_path, follow_symlinks=True):
    """
    Check if the target path is safely within the base directory.
    Prevents directory traversal attacks.
    """
    if follow_symlinks:
        match_path = os.path.realpath(target_path)
        base_dir = os.path.realpath(base_dir)
    else:
        match_path = os.path.abspath(target_path)
        base_dir = os.path.abspath(base_dir)
    
    return match_path.startswith(base_dir + os.sep)
