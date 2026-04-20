import datetime
from collections import defaultdict
from typing import List, Dict, Any, Tuple


def find_duplicates(files: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    buckets = defaultdict(list)
    for item in files:
        file_hash = item.get("hash")
        if file_hash:
            buckets[file_hash].append(item)
    return [group for group in buckets.values() if len(group) > 1]


def classify_clutter(files: List[Dict[str, Any]], days_threshold: int = 180, large_threshold: int = 500 * 1024) -> Dict[str, Any]:
    now = datetime.datetime.now().timestamp()
    stale_cutoff = now - days_threshold * 86400
    duplicates = find_duplicates(files)
    duplicate_paths = {item["path"] for group in duplicates for item in group}

    stale_files = [item for item in files if item["accessed"] <= stale_cutoff]
    large_files = [item for item in files if item["size"] >= large_threshold]

    clutter = {
        "stale_files": stale_files,
        "large_files": large_files,
        "duplicate_groups": duplicates,
        "duplicate_paths": duplicate_paths,
    }
    return clutter


def summarize_by_type(files: List[Dict[str, Any]]) -> Dict[str, int]:
    summary = defaultdict(int)
    for item in files:
        summary[item.get("type", "[no ext]")] += 1
    return dict(summary)


def summarize_size_distribution(files: List[Dict[str, Any]]) -> Dict[str, int]:
    buckets = {
        "<1MB": 0,
        "1-10MB": 0,
        "10-100MB": 0,
        "100MB-1GB": 0,
        ">1GB": 0,
    }
    for item in files:
        size = item["size"]
        if size < 1_048_576:
            buckets["<1MB"] += 1
        elif size < 10_485_760:
            buckets["1-10MB"] += 1
        elif size < 104_857_600:
            buckets["10-100MB"] += 1
        elif size < 1_073_741_824:
            buckets["100MB-1GB"] += 1
        else:
            buckets[">1GB"] += 1
    return buckets


def top_largest_files(files: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
    return sorted(files, key=lambda x: x["size"], reverse=True)[:limit]


def timeline_by_access(files: List[Dict[str, Any]]) -> List[Tuple[str, int]]:
    counts = defaultdict(int)
    for item in files:
        last_access = datetime.datetime.fromtimestamp(item["accessed"]).strftime("%Y-%m")
        counts[last_access] += 1
    return sorted(counts.items())
