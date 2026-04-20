import os
import time
from typing import List, Dict, Any
from .utils import compute_file_hash, parse_timestamp


def scan_directory(path: str, collect_hash: bool = True) -> List[Dict[str, Any]]:
    files = []
    path = os.path.abspath(path)
    for root, dirs, filenames in os.walk(path, topdown=True):
        for filename in filenames:
            file_path = os.path.join(root, filename)
            try:
                stat = os.stat(file_path)
            except (OSError, PermissionError):
                continue

            file_type = os.path.splitext(filename)[1].lower() or "[no ext]"
            size = stat.st_size
            accessed = stat.st_atime
            created = stat.st_ctime
            modified = stat.st_mtime
            file_info = {
                "path": file_path,
                "name": filename,
                "type": file_type,
                "size": size,
                "accessed": accessed,
                "modified": modified,
                "created": created,
                "accessed_display": parse_timestamp(accessed),
                "modified_display": parse_timestamp(modified),
                "created_display": parse_timestamp(created),
            }
            if collect_hash:
                try:
                    file_info["hash"] = compute_file_hash(file_path)
                except (OSError, PermissionError):
                    file_info["hash"] = None
            else:
                file_info["hash"] = None

            files.append(file_info)
    return files
