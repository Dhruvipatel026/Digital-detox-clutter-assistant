import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
from .scanner import scan_directory
from .analyzer import classify_clutter, summarize_by_type, summarize_size_distribution, top_largest_files, timeline_by_access
from .notifier import ask_delete
from .recycle import safe_delete
from .reports import export_csv, plot_file_type_breakdown, plot_size_distribution, plot_access_timeline, plot_largest_files
from .utils import human_readable_size


class DetoxAssistantGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Digital Detox Clutter Assistant")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # Variables
        self.scan_path = tk.StringVar(value=os.getcwd())
        self.days_threshold = tk.IntVar(value=180)
        self.large_threshold = tk.IntVar(value=500)
        self.files = []
        self.clutter = {}

        # Show welcome pop-up
        messagebox.showinfo("Welcome", "Welcome to Digital Detox Clutter Assistant!\n\nScan your directories to find and manage digital clutter.")

        # UI Elements
        self.create_widgets()

    def create_widgets(self):
        # Frame for inputs
        input_frame = ttk.LabelFrame(self.root, text="Scan Settings", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Directory:").grid(row=0, column=0, sticky="w")
        ttk.Entry(input_frame, textvariable=self.scan_path, width=50).grid(row=0, column=1, padx=5)
        ttk.Button(input_frame, text="Browse", command=self.browse_directory).grid(row=0, column=2)

        ttk.Label(input_frame, text="Stale Threshold (days):").grid(row=1, column=0, sticky="w")
        ttk.Spinbox(input_frame, from_=1, to=3650, textvariable=self.days_threshold).grid(row=1, column=1, sticky="w")

        ttk.Label(input_frame, text="Large File Threshold (KB):").grid(row=2, column=0, sticky="w")
        ttk.Spinbox(input_frame, from_=1, to=1000000, textvariable=self.large_threshold).grid(row=2, column=1, sticky="w")

        ttk.Button(input_frame, text="Scan Directory", command=self.start_scan).grid(row=3, column=0, columnspan=3, pady=10)

        # Progress bar
        self.progress = ttk.Progressbar(self.root, orient="horizontal", mode="indeterminate")
        self.progress.pack(fill="x", padx=10, pady=5)

        # Results frame
        results_frame = ttk.LabelFrame(self.root, text="Results", padding=10)
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.results_text = tk.Text(results_frame, wrap="word", height=15)
        scrollbar = ttk.Scrollbar(results_frame, command=self.results_text.yview)
        self.results_text.config(yscrollcommand=scrollbar.set)
        self.results_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Action buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=5)

        ttk.Button(button_frame, text="Show Charts", command=self.show_charts).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Export CSV", command=self.export_csv).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Clean Clutter", command=self.clean_clutter).pack(side="left", padx=5)

    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.scan_path.set(directory)

    def start_scan(self):
        self.progress.start()
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Scanning directory...\n")

        def scan():
            try:
                path = self.scan_path.get()
                if not os.path.isdir(path):
                    messagebox.showerror("Error", "Invalid directory path")
                    return

                self.files = scan_directory(path)
                self.clutter = classify_clutter(
                    self.files,
                    days_threshold=self.days_threshold.get(),
                    large_threshold=self.large_threshold.get() * 1024
                )

                self.display_results()
            except Exception as e:
                messagebox.showerror("Error", f"Scan failed: {str(e)}")
            finally:
                self.progress.stop()

        threading.Thread(target=scan, daemon=True).start()

    def display_results(self):
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, f"Scanned {len(self.files)} files.\n\n")
        self.results_text.insert(tk.END, f"Stale files: {len(self.clutter['stale_files'])}\n")
        self.results_text.insert(tk.END, f"Large files: {len(self.clutter['large_files'])}\n")
        self.results_text.insert(tk.END, f"Duplicate groups: {len(self.clutter['duplicate_groups'])}\n")

        if self.clutter['stale_files']:
            self.results_text.insert(tk.END, "\nStale Files:\n")
            for f in self.clutter['stale_files'][:10]:  # Show first 10
                self.results_text.insert(tk.END, f"  {f['path']} ({human_readable_size(f['size'])})\n")

        if self.clutter['large_files']:
            self.results_text.insert(tk.END, "\nLarge Files:\n")
            for f in self.clutter['large_files'][:10]:
                self.results_text.insert(tk.END, f"  {f['path']} ({human_readable_size(f['size'])})\n")

        if self.clutter['duplicate_groups']:
            self.results_text.insert(tk.END, "\nDuplicate Groups:\n")
            for i, group in enumerate(self.clutter['duplicate_groups'][:5], 1):
                self.results_text.insert(tk.END, f"  Group {i}: {len(group)} files\n")

    def show_charts(self):
        if not self.files:
            messagebox.showwarning("Warning", "No scan results to display")
            return

        type_summary = summarize_by_type(self.files)
        size_summary = summarize_size_distribution(self.files)
        access_timeline = timeline_by_access(self.files)
        largest = top_largest_files(self.files)

        plot_file_type_breakdown(type_summary)
        plot_size_distribution(size_summary)
        plot_access_timeline(access_timeline)
        plot_largest_files(largest)

    def export_csv(self):
        if not self.files:
            messagebox.showwarning("Warning", "No scan results to export")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if file_path:
            export_csv(self.files, file_path)
            messagebox.showinfo("Success", f"Exported to {file_path}")

    def clean_clutter(self):
        if not self.clutter:
            messagebox.showwarning("Warning", "No clutter data available")
            return

        # Clean stale files
        for item in self.clutter['stale_files']:
            choice = ask_delete(item['path'])
            if choice == 'y':
                try:
                    safe_delete(item['path'])
                    self.results_text.insert(tk.END, f"Moved to recycle: {item['path']}\n")
                except Exception as e:
                    self.results_text.insert(tk.END, f"Failed to move: {e}\n")

        # Clean large files
        for item in self.clutter['large_files']:
            choice = ask_delete(item['path'])
            if choice == 'y':
                try:
                    safe_delete(item['path'])
                    self.results_text.insert(tk.END, f"Moved to recycle: {item['path']}\n")
                except Exception as e:
                    self.results_text.insert(tk.END, f"Failed to move: {e}\n")

        # Clean duplicates
        for group in self.clutter['duplicate_groups']:
            choice = ask_delete(group[0]['path'])
            if choice == 'y':
                for item in group[1:]:
                    try:
                        safe_delete(item['path'])
                        self.results_text.insert(tk.END, f"Removed duplicate: {item['path']}\n")
                    except Exception as e:
                        self.results_text.insert(tk.END, f"Failed to remove duplicate: {e}\n")

        messagebox.showinfo("Done", "Clutter cleanup completed. Check the recycle folder for moved files.")


def run_gui():
    root = tk.Tk()
    app = DetoxAssistantGUI(root)
    root.mainloop()
