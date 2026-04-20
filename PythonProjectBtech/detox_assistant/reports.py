import csv
import os
from typing import List, Dict, Any, Optional
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("darkgrid")


def export_csv(files: List[Dict[str, Any]], output_path: str) -> None:
    fieldnames = ["path", "name", "type", "size", "accessed_display", "modified_display", "created_display", "hash"]
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in files:
            writer.writerow({k: item.get(k, "") for k in fieldnames})


def plot_file_type_breakdown(type_summary: Dict[str, int], output_path: Optional[str] = None) -> None:
    labels = list(type_summary.keys())
    values = list(type_summary.values())
    plt.figure(figsize=(8, 6))
    plt.pie(values, labels=labels, autopct="%.1f%%", startangle=140)
    plt.title("File Types Breakdown")
    plt.tight_layout()
    if output_path:
        plt.savefig(output_path)
    else:
        plt.show()


def plot_size_distribution(size_summary: Dict[str, int], output_path: Optional[str] = None) -> None:
    labels = list(size_summary.keys())
    values = list(size_summary.values())
    plt.figure(figsize=(8, 5))
    sns.barplot(x=labels, y=values, palette="muted")
    plt.title("File Size Distribution")
    plt.xlabel("Bucket")
    plt.ylabel("File Count")
    plt.tight_layout()
    if output_path:
        plt.savefig(output_path)
    else:
        plt.show()


def plot_access_timeline(access_timeline: List[tuple], output_path: Optional[str] = None) -> None:
    labels = [item[0] for item in access_timeline]
    counts = [item[1] for item in access_timeline]
    plt.figure(figsize=(10, 4))
    sns.lineplot(x=labels, y=counts, marker="o")
    plt.xticks(rotation=45)
    plt.title("Usage Frequency Over Time")
    plt.xlabel("Year-Month")
    plt.ylabel("Accessed Files")
    plt.tight_layout()
    if output_path:
        plt.savefig(output_path)
    else:
        plt.show()


def plot_largest_files(files: List[Dict[str, Any]], output_path: Optional[str] = None) -> None:
    labels = [os.path.basename(item["path"]) for item in files]
    sizes = [item["size"] / (1024 * 1024) for item in files]
    plt.figure(figsize=(10, 6))
    sns.barplot(x=sizes, y=labels, palette="deep")
    plt.title("Largest Files (MB)")
    plt.xlabel("Size (MB)")
    plt.ylabel("File")
    plt.tight_layout()
    if output_path:
        plt.savefig(output_path)
    else:
        plt.show()
