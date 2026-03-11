def format_size(size_bytes):
    """Format bytes to human readable string."""
    if size_bytes == 0:
        return "0 B"
    size_name = ("B", "KB", "MB", "GB", "TB")
    i = 0
    p = size_bytes
    while p >= 1024 and i < len(size_name) - 1:
        p /= 1024.0
        i += 1
    return f"{p:.2f} {size_name[i]}"

def get_file_extension(filename):
    """Get the file extension reliably."""
    if '.' not in filename:
        return ""
    return filename.rsplit('.', 1)[1].lower()
