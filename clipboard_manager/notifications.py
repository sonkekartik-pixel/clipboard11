# clipboard_manager/notifications.py
from plyer import notification

class NotificationManager:
    def show_toast(self, message: str):
        try:
            notification.notify(
                title="Clipboard History",
                message=message,
                timeout=1.5
            )
        except Exception:
            pass

    def show_delete_warning(self, count: int, final: bool = False):
        if final:
            message = f"{count} entries will be deleted today. Click to review."
        else:
            message = f"{count} clipboard entries will be deleted soon."
        try:
            notification.notify(
                title="Clipboard History",
                message=message,
                timeout=5
            )
        except Exception:
            pass