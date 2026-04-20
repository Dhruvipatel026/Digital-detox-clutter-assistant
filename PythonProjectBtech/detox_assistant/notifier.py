import logging
import platform

try:
    from plyer import notification
except ImportError:
    notification = None

try:
    from win10toast import ToastNotifier
except ImportError:
    ToastNotifier = None

try:
    import tkinter as tk
    from tkinter import messagebox
except ImportError:
    tk = None
    messagebox = None

logger = logging.getLogger(__name__)


def send_notification(title: str, message: str) -> None:
    system = platform.system()
    try:
        if system == "Windows" and ToastNotifier is not None:
            toaster = ToastNotifier()
            toaster.show_toast(title, message, duration=8, threaded=True)
        elif notification is not None:
            notification.notify(title=title, message=message, timeout=8)
        else:
            logger.info("Notification: %s - %s", title, message)
    except Exception as exc:
        logger.warning("Failed to send notification: %s", exc)


def gui_confirm_delete(file_path: str) -> str:
    if tk is None or messagebox is None:
        return None

    try:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        answer = messagebox.askyesnocancel(
            "Digital Detox Clutter Assistant",
            f"Remove this file from disk and move it to the recycle folder?\n\n{file_path}",
        )
        root.destroy()
        if answer is True:
            return "y"
        if answer is False:
            return "n"
        return "r"
    except Exception:
        return None


def ask_delete(file_path: str) -> str:
    send_notification("Digital Detox Clutter Assistant", f"Potential clutter found:\n{file_path}")
    gui_choice = gui_confirm_delete(file_path)
    if gui_choice is not None:
        return gui_choice

    while True:
        answer = input(f"Delete this file? [y/n/r] (y=Yes, n=No, r=Remind later): ").strip().lower()
        if answer in {"y", "n", "r"}:
            return answer
        print("Please enter 'y', 'n', or 'r'.")
