import os
import shutil
from pathlib import Path
from typing import Optional


def get_recycle_base(file_path: Optional[str] = None) -> str:
    """Get recycle folder on the same drive as the file, or on C: if no file specified."""
    if file_path:
        # Get the drive of the file
        abs_path = os.path.abspath(file_path)
        drive = os.path.splitdrive(abs_path)[0]  # e.g., 'D:' or 'C:'
        recycle_dir = Path(drive) / ".digital_detox_recycle"
    else:
        # Default to home directory recycle
        home = Path.home()
        recycle_dir = home / ".digital_detox_recycle"
    
    recycle_dir.mkdir(parents=True, exist_ok=True)
    return str(recycle_dir)


def safe_delete(file_path: str, recycle_base: Optional[str] = None) -> str:
    if recycle_base is None:
        # Create recycle folder on the same drive as the file
        recycle_base = get_recycle_base(file_path)

    file_path = os.path.abspath(file_path)
    filename = os.path.basename(file_path)
    target_path = os.path.join(recycle_base, filename)
    
    # Handle name collisions
    counter = 1
    base_name, ext = os.path.splitext(filename)
    while os.path.exists(target_path):
        target_path = os.path.join(recycle_base, f"{base_name}_{counter}{ext}")
        counter += 1
    
    shutil.move(file_path, target_path)
    return target_path


def list_recycle_contents(recycle_base: Optional[str] = None) -> list:
    if recycle_base is None:
        recycle_base = get_recycle_base()
    contents = []
    for root, _, files in os.walk(recycle_base):
        for name in files:
            contents.append(os.path.join(root, name))
    return contents
