import tkinter as tk
import customtkinter as ctk
from datetime import datetime, timedelta

# Claymorphism palette — soft, warm, lifted
BG_CANVAS = "#e8eef5"
BG_MAIN = "#f0f4fa"
BG_CARD = "#ffffff"
BG_ELEVATED = "#f5f8fd"
BG_INACTIVE_PILL = "#eaeff5"
ACCENT_PURPLE = "#9f7aea"
ACCENT_BLUE = "#4299e1"
ACCENT_ORANGE = "#ed8936"
TEXT_PRIMARY = "#2d3748"
TEXT_SECONDARY = "#718096"
TEXT_MUTED = "#a0aec0"
BORDER_SUBTLE = "#eaeff5"

def get_entry_type(text):
    text_stripped = text.strip()
    if text_stripped.startswith(("http://", "https://", "www.")) or (len(text_stripped.split()) == 1 and "." in text_stripped and "/" in text_stripped):
        return "URL"
    code_keywords = ["def ", "import ", "const ", "let ", "var ", "function ", "class ", "SELECT ", "INSERT ", "UPDATE ", "html", "public ", "private ", "void ", "return ", "{", "}", "constData"]
    if any(kw in text for kw in code_keywords) or len(text.split('\n')) > 3:
        return "Code"
    return "Text"

def get_relative_time(date_str):
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        now = datetime.now()
        diff = now - dt
        if diff < timedelta(minutes=1):
            return "Just now"
        elif diff < timedelta(hours=1):
            mins = int(diff.total_seconds() / 60)
            return f"{mins}m ago"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"{hours}h ago"
        elif diff < timedelta(days=2):
            return "Yesterday"
        elif diff < timedelta(days=7):
            return f"{diff.days}d ago"
        else:
            return dt.strftime("%b %d")
    except Exception:
        return "Recent"

class PopupWindow(ctk.CTkToplevel):
    def __init__(self, db, on_copy_callback):
        super().__init__()
        self.db = db
        self.on_copy_callback = on_copy_callback
        self.title("Quick Recall - Claymorphism")
        self.geometry("430x490")
        self.resizable(False, False)
        self.configure(fg_color=BG_CANVAS)
        
        # Center on screen
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        width = 430
        height = 490
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

        self.attributes("-topmost", True)
        self._setup_ui()
        
        # Keyboard bindings
        self.bind("<Escape>", lambda e: self.withdraw())
        for i in range(1, 10):
            self.bind(str(i), lambda e, index=i: self._copy_by_numeric_index(index))
            self.bind(f"<KP_{i}>", lambda e, index=i: self._copy_by_numeric_index(index))  # Numpad
            
        self.search_job = None
        self.withdraw()

    def _setup_ui(self):
        # 1. Title
        self.title_lbl = ctk.CTkLabel(
            self, 
            text="⚡ Quick Recall", 
            font=("Roboto Slab", 16, "bold"), 
            text_color=TEXT_PRIMARY
        )
        self.title_lbl.pack(pady=(15, 5))
        
        # 2. Search entry
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self._on_search())
        self.search_entry = ctk.CTkEntry(
            self, 
            placeholder_text="Search clips... Press 1-9 to copy", 
            textvariable=self.search_var,
            fg_color=BG_CARD,
            border_color=BORDER_SUBTLE,
            border_width=1,
            corner_radius=12,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_MUTED,
            font=("Saira", 12),
            height=36
        )
        self.search_entry.pack(fill="x", padx=20, pady=(5, 10))
        
        # Glowing border on focus
        self.search_entry.bind("<FocusIn>", lambda e: self.search_entry.configure(border_color=ACCENT_PURPLE))
        self.search_entry.bind("<FocusOut>", lambda e: self.search_entry.configure(border_color=BORDER_SUBTLE))

        # 3. 3x3 Grid Frame
        self.grid_container = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_container.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        
        # Configure columns/rows equally
        for r in range(3):
            self.grid_container.grid_rowconfigure(r, weight=1)
            self.grid_container.grid_columnconfigure(r, weight=1)

        # 4. Keyboard Hint Footer
        self.hint_frame = ctk.CTkFrame(self, fg_color=BG_INACTIVE_PILL, corner_radius=10, height=32)
        self.hint_frame.pack(fill="x", padx=20, pady=(5, 15))
        self.hint_frame.pack_propagate(False)
        
        self.hint_lbl = ctk.CTkLabel(
            self.hint_frame,
            text="Press Esc to close  |  Press 1 - 9 to copy",
            font=("Saira", 10, "bold"),
            text_color=TEXT_SECONDARY
        )
        self.hint_lbl.pack(expand=True)

    def deiconify(self):
        """Override deiconify to apply a gorgeous fade-in opacity transition"""
        self.attributes("-alpha", 0.0)  # Start completely invisible
        super().deiconify()             # Show window
        self.focus_force()
        self.search_entry.focus_set()
        self._fade_in(0.0)              # Begin non-blocking smooth fade-in

    def _fade_in(self, current_alpha):
        if current_alpha < 0.98:
            new_alpha = min(0.98, current_alpha + 0.12)
            self.attributes("-alpha", new_alpha)
            self.after(12, lambda: self._fade_in(new_alpha))

    def refresh(self):
        # Clear grid items
        for widget in self.grid_container.winfo_children():
            widget.destroy()
        
        entries = self._get_entries()
        for idx, entry in enumerate(entries, 1):
            row = (idx - 1) // 3
            col = (idx - 1) % 3
            self._add_speed_card(entry, idx, row, col)
        
        self.search_entry.focus_set()

    def _on_search(self):
        if self.search_job:
            self.after_cancel(self.search_job)
        self.search_job = self.after(200, self.refresh)

    def _get_entries(self):
        query = self.search_var.get()
        if query:
            return self.db.search_entries(query, days=2, limit=9)
        return self.db.get_all_entries(days=2, limit=9)

    def _copy_by_numeric_index(self, index):
        entries = self._get_entries()
        if len(entries) >= index:
            entry = entries[index - 1]
            self._copy_entry(entry['text'])

    def _add_speed_card(self, entry, index, r, c):
        # Card frame bubble (white flat clay)
        card = ctk.CTkFrame(
            self.grid_container, 
            fg_color=BG_CARD, 
            border_color=BORDER_SUBTLE, 
            border_width=1, 
            corner_radius=16
        )
        card.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
        card.grid_propagate(False)
        
        # Header Row inside Card (Number Badge & Star)
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=8, pady=(6, 2))
        
        # Number Badge (Cyber Blue)
        num_badge = ctk.CTkLabel(
            header, 
            text=str(index), 
            font=("Saira", 9, "bold"), 
            text_color="#ffffff", 
            fg_color=ACCENT_BLUE,
            corner_radius=5,
            width=20,
            height=20
        )
        num_badge.pack(side="left")
        
        # Star Indicator on right
        if entry['is_favorite']:
            star_lbl = ctk.CTkLabel(
                header, 
                text="★", 
                font=("Saira", 12), 
                text_color=ACCENT_ORANGE
            )
            star_lbl.pack(side="right")
            
        # Text Preview (multiline display - 2 lines max)
        etype = get_entry_type(entry['text'])
        text_preview = entry['text'][:45].replace('\n', ' ') + ("..." if len(entry['text']) > 45 else "")
        
        text_lbl = ctk.CTkLabel(
            card, 
            text=text_preview, 
            font=("Saira", 11, "bold"), 
            text_color=TEXT_PRIMARY,
            anchor="nw",
            justify="left",
            cursor="hand2"
        )
        text_lbl.pack(fill="both", expand=True, padx=8, pady=2)
        
        # Bottom Timestamp & Source Row
        rel_time = get_relative_time(entry['last_used_at'])
        source_app = entry.get('source_app', 'Unknown')
        lbl_text = rel_time
        if source_app and source_app != "Unknown":
            lbl_text += f" via {source_app}"
            
        time_lbl = ctk.CTkLabel(
            card, 
            text=lbl_text, 
            font=("Saira", 9), 
            text_color=TEXT_MUTED,
            anchor="w"
        )
        time_lbl.pack(fill="x", side="bottom", padx=8, pady=(2, 6))
        
        # Hover highlights
        def on_enter(e):
            card.configure(fg_color=BG_ELEVATED, border_color=ACCENT_PURPLE)
        def on_leave(e):
            card.configure(fg_color=BG_CARD, border_color=BORDER_SUBTLE)
            
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        text_lbl.bind("<Enter>", on_enter)
        text_lbl.bind("<Leave>", on_leave)
        
        # Click copy bindings
        card.bind("<Button-1>", lambda e, t=entry['text']: self._copy_entry(t))
        text_lbl.bind("<Button-1>", lambda e, t=entry['text']: self._copy_entry(t))

    def _copy_entry(self, text):
        self.on_copy_callback(text)
        self.db.insert_entry(text)  # Bump timestamp
        self.withdraw()
