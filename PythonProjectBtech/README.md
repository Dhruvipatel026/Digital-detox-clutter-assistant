# Digital Detox Clutter Assistant

A Python application to scan directories, identify digital clutter, and help manage unused, duplicate, or oversized files.

## Features

- Scans selected folders and collects metadata for each file
- Detects duplicates using file hashes
- Identifies potential clutter by last access date, file size, and duplicates
- Generates visual reports using `matplotlib` and `seaborn`
- Sends desktop notifications when clutter is found
- Provides a safe recoverable "Recycle" folder for deleted files
- Exports analysis reports to CSV
- Interactive GUI for easy use

## Installation

```powershell
python -m pip install -r requirements.txt
```

## Usage

### GUI Mode (Recommended)
```powershell
python main.py --gui
```

### Command Line
```powershell
python main.py --path . --days 180 --large-threshold 100
```

Options:

- `--path`: Directory to scan
- `--days`: Access threshold for clutter in days (default 180)
- `--large-threshold`: Large-file threshold in MB (default 100)
- `--export-csv`: Export a CSV report
- `--show-plots`: Show charts after analysis

## Notes

- Deleted files are moved to a local safe recycle folder under the user home directory
- Works on Windows and other platforms
- Handles permission errors and missing files gracefully
