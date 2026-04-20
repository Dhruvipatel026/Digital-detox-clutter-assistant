import argparse
import os
from typing import List
from .scanner import scan_directory
from .analyzer import classify_clutter, summarize_by_type, summarize_size_distribution, top_largest_files, timeline_by_access
from .notifier import ask_delete, send_notification
from .recycle import safe_delete, get_recycle_base
from .reports import export_csv, plot_file_type_breakdown, plot_size_distribution, plot_access_timeline, plot_largest_files
from .utils import human_readable_size


def describe_clutter(clutter: dict) -> None:
    print("\n=== Digital Detox Clutter Summary ===")
    print(f"Stale files: {len(clutter['stale_files'])}")
    print(f"Large files: {len(clutter['large_files'])}")
    print(f"Duplicate groups: {len(clutter['duplicate_groups'])}")
    print(f"Recycle folder: {get_recycle_base()}")


def choose_files_for_cleanup(files: List[dict], label: str) -> None:
    for item in files:
        print(f"\n{label}: {item['path']}")
        print(f"  Size: {human_readable_size(item['size'])}")
        print(f"  Last accessed: {item['accessed_display']}")
        choice = ask_delete(item['path'])
        if choice == 'y':
            try:
                target = safe_delete(item['path'])
                print(f"  Moved to recycle: {target}")
            except Exception as exc:
                print(f"  Failed to move: {exc}")
        elif choice == 'n':
            print("  Skipped.")
        else:
            print("  Remind later.")


def review_duplicates(duplicates: List[list]) -> None:
    print("\n=== Duplicate File Groups ===")
    for index, group in enumerate(duplicates, start=1):
        print(f"Group {index} ({len(group)} files)")
        for item in group:
            print(f"  {item['path']} ({human_readable_size(item['size'])})")
        answer = ask_delete(group[0]['path'])
        if answer == 'y':
            for item in group[1:]:
                try:
                    target = safe_delete(item['path'])
                    print(f"  Removed duplicate: {target}")
                except Exception as exc:
                    print(f"  Failed to move duplicate: {exc}")
        else:
            print("  Keeping duplicate group.")


def run() -> None:
    parser = argparse.ArgumentParser(description="Digital Detox Clutter Assistant")
    parser.add_argument("--path", "-p", default='.', help="Directory path to scan")
    parser.add_argument("--days", type=int, default=180, help="Mark files not accessed in this many days as clutter")
    parser.add_argument("--large-threshold", type=int, default=500, help="Large file threshold in KB")
    parser.add_argument("--export-csv", help="Export full file scan report to CSV")
    parser.add_argument("--show-plots", action="store_true", help="Display charts after analysis")
    args = parser.parse_args()

    scan_path = os.path.abspath(args.path)
    if not os.path.isdir(scan_path):
        raise SystemExit(f"Path not found: {scan_path}")

    print(f"Scanning: {scan_path}")
    files = scan_directory(scan_path)
    clutter = classify_clutter(files, days_threshold=args.days, large_threshold=args.large_threshold * 1024)

    describe_clutter(clutter)
    if args.export_csv:
        export_csv(files, args.export_csv)
        print(f"Exported CSV report to: {args.export_csv}")

    type_summary = summarize_by_type(files)
    size_summary = summarize_size_distribution(files)
    access_timeline = timeline_by_access(files)
    largest = top_largest_files(files)

    if args.show_plots:
        plot_file_type_breakdown(type_summary)
        plot_size_distribution(size_summary)
        plot_access_timeline(access_timeline)
        plot_largest_files(largest)

    if clutter['stale_files']:
        send_notification("Digital Detox Clutter Assistant", "Stale files detected in your scan.")
        choose_files_for_cleanup(clutter['stale_files'], "Stale file")

    if clutter['large_files']:
        send_notification("Digital Detox Clutter Assistant", "Large files detected in your scan.")
        choose_files_for_cleanup(clutter['large_files'], "Large file")

    if clutter['duplicate_groups']:
        send_notification("Digital Detox Clutter Assistant", "Duplicate files detected.")
        review_duplicates(clutter['duplicate_groups'])

    print("\nScan complete. Check the recycle folder if you moved files.")
