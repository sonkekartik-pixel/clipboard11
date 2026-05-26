import tkinter as tk
import customtkinter as ctk
from datetime import datetime, timedelta
from tkinter import Menu, messagebox

ctk.set_appearance_mode("light")

# Claymorphism palette — soft, warm, lifted
BG_CANVAS = "#e8eef5"
BG_MAIN = "#f0f4fa"
BG_CARD = "#ffffff"
BG_ELEVATED = "#f5f8fd"
BG_INACTIVE_PILL = "#eaeff5"
ACCENT_PURPLE = "#9f7aea"
ACCENT_BLUE = "#4299e1"
ACCENT_GREEN = "#48bb78"
ACCENT_ORANGE = "#ed8936"
TEXT_PRIMARY = "#2d3748"
TEXT_SECONDARY = "#718096"
TEXT_MUTED = "#a0aec0"
BORDER_SUBTLE = "#eaeff5"

def format_entry(entry):
    """Helper for testing and consistent formatting"""
    star = "★" if entry['is_favorite'] else "☆"
    text = entry['text']
    return f"{star} {text}"

def get_entry_type(text):
    text_stripped = text.strip()
    if text_stripped.startswith(("http://", "https://", "www.")) or (len(text_stripped.split()) == 1 and "." in text_stripped and "/" in text_stripped):
        return "URL"
    
    # Heuristics for code detection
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
            return f"{mins} min ago" if mins > 1 else "1 min ago"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"{hours} hours ago" if hours > 1 else "1 hour ago"
        elif diff < timedelta(days=2):
            return "Yesterday"
        elif diff < timedelta(days=7):
            return f"{diff.days} days ago"
        else:
            return dt.strftime("%b %d")
    except Exception:
        return "Recent"

class DashboardWindow(ctk.CTkToplevel):
    def __init__(self, db, on_copy_callback):
        super().__init__()
        self.db = db
        self.on_copy_callback = on_copy_callback
        self.title("ClipVault - Claymorphism")
        self.geometry("900x680")
        self.resizable(False, False)
        self.configure(fg_color=BG_CANVAS)
        
        # Center the window
        self.update_idletasks()
        width = 900
        height = 680
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # Filter states
        self.active_sidebar_filter = "All Clips"
        self.active_chip_filter = "All"
        self.search_job = None
        
        self._setup_ui()
        self.withdraw()  # Start hidden

    def _setup_ui(self):
        # Outer container frame (app-container)
        self.container = ctk.CTkFrame(
            self, 
            fg_color=BG_MAIN, 
            corner_radius=24,
            border_color=BORDER_SUBTLE,
            border_width=1
        )
        self.container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Grid Configuration
        self.container.grid_columnconfigure(0, minsize=260, weight=0)
        self.container.grid_columnconfigure(1, weight=1)
        self.container.grid_rowconfigure(0, weight=0) # Header
        self.container.grid_rowconfigure(1, weight=1) # Central Panel (Sidebar + Content)
        self.container.grid_rowconfigure(2, weight=0) # Footer
        
        # ----------------- HEADER PANEL -----------------
        self._setup_header()
        
        # ----------------- SIDEBAR PANEL -----------------
        self._setup_sidebar()
        
        # ----------------- MAIN CONTENT PANEL ------------
        self._setup_main_content()
        
        # ----------------- FOOTER PANEL ------------------
        self._setup_footer()

    def _setup_header(self):
        self.header_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(16, 8))
        
        # Brand
        self.brand_frame = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.brand_frame.pack(side="left", fill="y")
        
        # CV Icon box (Clay gradient background)
        self.logo_box = ctk.CTkFrame(self.brand_frame, width=52, height=52, fg_color=ACCENT_PURPLE, corner_radius=16)
        self.logo_box.pack(side="left", padx=(0, 16))
        self.logo_box.pack_propagate(False)
        
        self.logo_label = ctk.CTkLabel(
            self.logo_box, 
            text="CV", 
            font=("Roboto Slab", 20, "bold"), 
            text_color="#ffffff"
        )
        self.logo_label.pack(expand=True)
        
        # Title and Subtitle texts
        self.text_frame = ctk.CTkFrame(self.brand_frame, fg_color="transparent")
        self.text_frame.pack(side="left")
        
        self.title_lbl = ctk.CTkLabel(
            self.text_frame, 
            text="ClipVault", 
            font=("Roboto Slab", 26, "bold"), 
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        self.title_lbl.pack(anchor="w")
        
        self.subtitle_lbl = ctk.CTkLabel(
            self.text_frame, 
            text="Clipboard History Manager", 
            font=("Saira", 12), 
            text_color=TEXT_MUTED,
            anchor="w"
        )
        self.subtitle_lbl.pack(anchor="w")
        
        # Stats Boxes Row
        self.stats_row = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.stats_row.pack(side="right", fill="y")
        
        self.stat_boxes = {}
        for key, name in [("total", "Total Clips"), ("favs", "Favorites"), ("today", "Today")]:
            box = ctk.CTkFrame(
                self.stats_row, 
                fg_color=BG_CARD, 
                corner_radius=16, 
                border_color=BORDER_SUBTLE, 
                border_width=1,
                width=110,
                height=65
            )
            box.pack(side="left", padx=6)
            box.pack_propagate(False)
            
            num_lbl = ctk.CTkLabel(
                box, 
                text="0", 
                font=("Roboto Slab", 24, "bold"), 
                text_color=ACCENT_PURPLE
            )
            num_lbl.pack(pady=(4, 0))
            
            lbl = ctk.CTkLabel(
                box, 
                text=name.upper(), 
                font=("Saira", 9, "bold"), 
                text_color=TEXT_MUTED
            )
            lbl.pack(pady=(0, 4))
            
            self.stat_boxes[key] = num_lbl

    def _setup_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.sidebar_frame.grid(row=1, column=0, sticky="nsew", padx=(16, 8), pady=8)
        
        title_lbl = ctk.CTkLabel(
            self.sidebar_frame, 
            text="LIBRARY", 
            font=("Roboto Slab", 10, "bold"), 
            text_color=TEXT_MUTED,
            anchor="w"
        )
        title_lbl.pack(fill="x", padx=12, pady=(0, 8))
        
        self.nav_items_data = [
            {"label": "All Clips", "icon": "📋"},
            {"label": "Favorites", "icon": "★"},
            {"label": "Text", "icon": "📝"},
            {"label": "Code", "icon": "💻"},
            {"label": "URLs", "icon": "🌐"},
            {"label": "Images", "icon": "🖼"}
        ]
        
        self.sidebar_buttons = {}
        
        for item in self.nav_items_data:
            lbl = item["label"]
            icon = item["icon"]
            
            # Clickable container frame
            frame = ctk.CTkFrame(
                self.sidebar_frame, 
                fg_color="transparent", 
                corner_radius=14,
                height=48
            )
            frame.pack(fill="x", pady=3)
            frame.pack_propagate(False)
            
            # Icon Box
            icon_box = ctk.CTkFrame(frame, width=32, height=32, fg_color=BG_ELEVATED, corner_radius=10)
            icon_box.pack(side="left", padx=8, pady=8)
            icon_box.pack_propagate(False)
            
            icon_lbl = ctk.CTkLabel(icon_box, text=icon, font=("Saira", 14))
            icon_lbl.pack(expand=True)
            
            # Text
            text_lbl = ctk.CTkLabel(frame, text=lbl, font=("Saira", 14, "bold"), text_color=TEXT_SECONDARY)
            text_lbl.pack(side="left", padx=4)
            
            # Count Badge
            count_box = ctk.CTkFrame(frame, fg_color=BG_ELEVATED, corner_radius=8)
            count_box.pack(side="right", padx=10)
            
            count_lbl = ctk.CTkLabel(count_box, text="0", font=("Saira", 11, "bold"), text_color=TEXT_MUTED, padx=6, pady=2)
            count_lbl.pack()
            
            # Click callbacks
            def make_click_binding(target=lbl):
                def click(e):
                    self._on_sidebar_click(target)
                return click
                
            cb = make_click_binding()
            
            # Hover bindings
            def make_hover(f=frame, ib=icon_box, il=icon_lbl, tl=text_lbl, l=lbl, callback=cb):
                def enter(e):
                    if self.active_sidebar_filter != l:
                        f.configure(fg_color=BG_ELEVATED)
                        tl.configure(text_color=TEXT_PRIMARY)
                def leave(e):
                    if self.active_sidebar_filter != l:
                        f.configure(fg_color="transparent")
                        tl.configure(text_color=TEXT_SECONDARY)
                    
                f.bind("<Enter>", enter)
                f.bind("<Leave>", leave)
                f.bind("<Button-1>", callback)
                icon_box.bind("<Button-1>", callback)
                icon_lbl.bind("<Button-1>", callback)
                text_lbl.bind("<Button-1>", callback)
                count_box.bind("<Button-1>", callback)
                count_lbl.bind("<Button-1>", callback)
            
            make_hover()
            
            self.sidebar_buttons[lbl] = {
                "frame": frame,
                "icon_box": icon_box,
                "icon_lbl": icon_lbl,
                "text_lbl": text_lbl,
                "count_box": count_box,
                "count_lbl": count_lbl
            }
        
        self._update_sidebar_styles()

    def _setup_main_content(self):
        self.content_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.content_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 16), pady=8)
        
        # 1. Search Box
        self.search_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.search_frame.pack(fill="x", pady=(0, 10))
        
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self._on_search())
        self.search_entry = ctk.CTkEntry(
            self.search_frame, 
            placeholder_text="Search your clips...", 
            textvariable=self.search_var,
            fg_color=BG_CARD,
            border_color=BORDER_SUBTLE,
            border_width=1,
            corner_radius=14,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_MUTED,
            font=("Saira", 14),
            height=48
        )
        self.search_entry.pack(fill="x")
        
        self.search_entry.bind("<FocusIn>", lambda e: self.search_entry.configure(border_color=ACCENT_PURPLE))
        self.search_entry.bind("<FocusOut>", lambda e: self.search_entry.configure(border_color=BORDER_SUBTLE))
        
        # 2. Content Header & Chips
        self.subheader_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.subheader_frame.pack(fill="x", pady=6)
        
        self.list_title_lbl = ctk.CTkLabel(
            self.subheader_frame, 
            text="Recent Clips", 
            font=("Roboto Slab", 17, "bold"), 
            text_color=TEXT_PRIMARY
        )
        self.list_title_lbl.pack(side="left")
        
        self.chips_row = ctk.CTkFrame(self.subheader_frame, fg_color="transparent")
        self.chips_row.pack(side="right")
        
        self.chip_buttons = {}
        for chip in ["All", "Text", "Code", "URLs"]:
            chip_btn = ctk.CTkFrame(
                self.chips_row, 
                fg_color=BG_CARD, 
                corner_radius=10,
                height=32
            )
            chip_btn.pack(side="left", padx=3)
            
            chip_lbl = ctk.CTkLabel(
                chip_btn, 
                text=chip, 
                font=("Saira", 12, "bold"), 
                text_color=TEXT_MUTED,
                padx=14,
                pady=6
            )
            chip_lbl.pack()
            
            def make_chip_click(target=chip):
                return lambda e: self._on_chip_click(target)
            
            click_cb = make_chip_click()
            
            def make_chip_hover(cb=chip_btn, cl=chip_lbl, name=chip, callback=click_cb):
                def enter(e):
                    if self.active_chip_filter != name:
                        cl.configure(text_color=TEXT_SECONDARY)
                def leave(e):
                    if self.active_chip_filter != name:
                        cl.configure(text_color=TEXT_MUTED)
                
                cb.bind("<Enter>", enter)
                cb.bind("<Leave>", leave)
                cb.bind("<Button-1>", callback)
                chip_lbl.bind("<Button-1>", callback)
                
            make_chip_hover()
            
            self.chip_buttons[chip] = {
                "btn": chip_btn,
                "lbl": chip_lbl
            }
            
        self._update_chip_styles()
            
        # 3. Dynamic Scrollable list
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.content_frame, 
            fg_color="transparent",
            label_text=""
        )
        self.scroll_frame.pack(fill="both", expand=True, pady=(5, 0))

    def _setup_footer(self):
        self.footer_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.footer_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, pady=(8, 16))
        
        # Shortcuts on left
        self.shortcuts_lbl = ctk.CTkLabel(
            self.footer_frame, 
            text="Ctrl+Shift+V  Quick Recall     |     Ctrl+C  Copy", 
            font=("Saira", 12), 
            text_color=TEXT_MUTED
        )
        self.shortcuts_lbl.pack(side="left")
        
        # Buttons on right
        self.btn_row = ctk.CTkFrame(self.footer_frame, fg_color="transparent")
        self.btn_row.pack(side="right")
        
        # Clear All (ghost button)
        self.clear_btn = ctk.CTkButton(
            self.btn_row, 
            text="Clear All", 
            command=self._on_clear_all,
            fg_color=BG_CARD,
            hover_color=BG_ELEVATED,
            text_color=TEXT_SECONDARY,
            corner_radius=12,
            font=("Saira", 13, "bold"),
            height=38,
            width=100
        )
        self.clear_btn.pack(side="left", padx=5)
        
        # Quick Recall (gold button)
        self.recall_btn = ctk.CTkButton(
            self.btn_row, 
            text="Quick Recall", 
            command=self._on_quick_recall,
            fg_color=ACCENT_PURPLE,
            hover_color="#805ad5",
            text_color="#ffffff",
            corner_radius=12,
            font=("Saira", 13, "bold"),
            height=38,
            width=120
        )
        self.recall_btn.pack(side="left", padx=5)

    def _on_sidebar_click(self, selection):
        self.active_sidebar_filter = selection
        self._update_sidebar_styles()
        self.refresh()

    def _update_sidebar_styles(self):
        for lbl, widgets in self.sidebar_buttons.items():
            frame = widgets["frame"]
            icon_box = widgets["icon_box"]
            icon_lbl = widgets["icon_lbl"]
            text_lbl = widgets["text_lbl"]
            
            if lbl == self.active_sidebar_filter:
                frame.configure(fg_color="#f3ebff") # Soft clay wash
                icon_box.configure(fg_color=ACCENT_PURPLE)
                icon_lbl.configure(text_color="#ffffff")
                text_lbl.configure(text_color="#6b46c1")
            else:
                frame.configure(fg_color="transparent")
                icon_box.configure(fg_color=BG_ELEVATED)
                icon_lbl.configure(text_color=TEXT_PRIMARY)
                text_lbl.configure(text_color=TEXT_SECONDARY)

    def _on_chip_click(self, name):
        self.active_chip_filter = name
        self._update_chip_styles()
        self.refresh()

    def _update_chip_styles(self):
        for name, widgets in self.chip_buttons.items():
            btn = widgets["btn"]
            lbl = widgets["lbl"]
            
            if name == self.active_chip_filter:
                btn.configure(fg_color=ACCENT_PURPLE)
                lbl.configure(text_color="#ffffff")
            else:
                btn.configure(fg_color=BG_CARD)
                lbl.configure(text_color=TEXT_MUTED)

    def _on_search(self):
        if self.search_job:
            self.after_cancel(self.search_job)
        self.search_job = self.after(200, self.refresh)

    def _on_clear_all(self):
        ans = messagebox.askyesno("Clear History", "Are you sure you want to clear all non-favorites?")
        if ans:
            self.db.cleanup_old_entries(0)
            self.refresh()

    def _on_quick_recall(self):
        messagebox.showinfo("Quick Recall", "Global Hotkey: Press Ctrl+Shift+V anywhere to summon Quick Recall.")

    def refresh(self):
        # 1. Clear current list items
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        all_db_entries = self.db.get_all_entries(limit=None)
        total_cnt = len(all_db_entries)
        favs_cnt = sum(1 for e in all_db_entries if e['is_favorite'])
        
        # 2. Count types
        text_cnt = 0
        code_cnt = 0
        url_cnt = 0
        for e in all_db_entries:
            t = e.get('type', 'Text')
            if t == "Text":
                text_cnt += 1
            elif t == "Code":
                code_cnt += 1
            elif t == "URL":
                url_cnt += 1
                
        # 3. Update Library Sidebar counters
        self.sidebar_buttons["All Clips"]["count_lbl"].configure(text=str(total_cnt))
        self.sidebar_buttons["Favorites"]["count_lbl"].configure(text=str(favs_cnt))
        self.sidebar_buttons["Text"]["count_lbl"].configure(text=str(text_cnt))
        self.sidebar_buttons["Code"]["count_lbl"].configure(text=str(code_cnt))
        self.sidebar_buttons["URLs"]["count_lbl"].configure(text=str(url_cnt))
        self.sidebar_buttons["Images"]["count_lbl"].configure(text="0")
        
        # 4. Update Header dynamic Stats Boxes
        self.stat_boxes["total"].configure(text=str(total_cnt))
        self.stat_boxes["favs"].configure(text=str(favs_cnt))
        
        # Count today's entries
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_cnt = 0
        for e in all_db_entries:
            try:
                dt = datetime.strptime(e['last_used_at'], "%Y-%m-%d %H:%M:%S")
                if dt >= today:
                    today_cnt += 1
            except Exception:
                pass
        self.stat_boxes["today"].configure(text=str(today_cnt))
        
        # 5. Fetch and Filter at database level for maximum speed!
        query = self.search_var.get()
        
        db_type_filter = None
        if self.active_sidebar_filter in ["Text", "Code", "URLs"]:
            db_type_filter = "URL" if self.active_sidebar_filter == "URLs" else self.active_sidebar_filter
        elif self.active_chip_filter in ["Text", "Code", "URLs"] and self.active_sidebar_filter == "All Clips":
            db_type_filter = "URL" if self.active_chip_filter == "URLs" else self.active_chip_filter
            
        if query:
            filtered = self.db.search_entries(query, type_filter=db_type_filter, limit=40)
        else:
            filtered = self.db.get_all_entries(type_filter=db_type_filter, limit=40)
            
        # Post-filter for favorites or empty categories
        if self.active_sidebar_filter == "Favorites":
            filtered = [e for e in filtered if e['is_favorite']]
        elif self.active_sidebar_filter == "Images":
            filtered = []
            
        # Update Content Header Title
        self.list_title_lbl.configure(text=f"{self.active_sidebar_filter} - Recent")
        
        # 6. Render Card Lists
        for entry in filtered:
            self._add_entry_row(entry)

    def _add_entry_row(self, entry):
        # Card Frame (Using highly optimized native tk.Frame for maximum scroll performance)
        frame = tk.Frame(
            self.scroll_frame, 
            bg=BG_CARD, 
            highlightbackground=BORDER_SUBTLE,
            highlightcolor=ACCENT_PURPLE,
            highlightthickness=1,
            bd=0,
            height=70
        )
        frame.pack(fill="x", padx=5, pady=4)
        frame.pack_propagate(False)
        
        # Dynamic Icons
        etype = get_entry_type(entry['text'])
        eicon = "📝"
        if etype == "Code":
            eicon = "💻"
        elif etype == "URL":
            eicon = "🌐"
            
        icon_box = tk.Frame(frame, width=40, height=40, bg=BG_ELEVATED)
        icon_box.pack(side="left", padx=(12, 6), pady=15)
        icon_box.pack_propagate(False)
        
        icon_lbl = tk.Label(icon_box, text=eicon, font=("Saira", 14), bg=BG_ELEVATED, fg=TEXT_PRIMARY)
        icon_lbl.pack(expand=True)
        
        # Details container
        details_box = tk.Frame(frame, bg=BG_CARD)
        details_box.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        
        text_preview = entry['text'][:75].replace('\n', ' ') + ("..." if len(entry['text']) > 75 else "")
        text_lbl = tk.Label(
            details_box, 
            text=text_preview, 
            anchor="w", 
            font=("Saira", 13, "bold"), 
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
            cursor="hand2"
        )
        text_lbl.pack(anchor="w", fill="x", expand=True)
        
        info_row = tk.Frame(details_box, bg=BG_CARD)
        info_row.pack(anchor="w", fill="x")
        
        # Type Badge Pill (Native tk.Label with padding)
        badge_lbl = tk.Label(
            info_row, 
            text=etype.upper(), 
            font=("Saira", 8, "bold"), 
            fg=TEXT_SECONDARY, 
            bg=BG_INACTIVE_PILL,
            padx=6,
            pady=2
        )
        badge_lbl.pack(side="left")
        
        # Star Badge Pill
        star_badge = None
        if entry['is_favorite']:
            star_badge = tk.Label(
                info_row, 
                text="★ FAVORITE", 
                font=("Saira", 8, "bold"), 
                fg=ACCENT_ORANGE, 
                bg="#fef3c7",
                padx=6,
                pady=2
            )
            star_badge.pack(side="left", padx=(5, 0))
        
        # Time badge & source app
        rel_time = get_relative_time(entry['last_used_at'])
        source_lbl_text = rel_time
        source_app = entry.get('source_app', 'Unknown')
        if source_app and source_app != "Unknown":
            source_lbl_text += f"  •  via {source_app}"
            
        time_lbl = tk.Label(
            info_row, 
            text=source_lbl_text, 
            font=("Saira", 10), 
            fg=TEXT_MUTED,
            bg=BG_CARD
        )
        time_lbl.pack(side="left", padx=(10, 0))
        
        # 3-Dot Trigger Button (Flat, fast native tk.Button)
        menu_btn = tk.Button(
            frame, 
            text="⋮", 
            font=("Saira", 12, "bold"),
            bg=BG_ELEVATED, 
            activebackground=BORDER_SUBTLE, 
            fg=TEXT_MUTED,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            bd=0,
            width=3,
            height=1,
            cursor="hand2",
            command=lambda ent=entry: self._show_context_menu(ent)
        )
        menu_btn.pack(side="right", padx=12, pady=18)
        
        # Hover highlights (Optimized: native bg configure triggers instantly without Python canvas calculations)
        def on_enter(e):
            frame.configure(bg=BG_ELEVATED, highlightbackground=ACCENT_PURPLE)
            details_box.configure(bg=BG_ELEVATED)
            text_lbl.configure(bg=BG_ELEVATED)
            info_row.configure(bg=BG_ELEVATED)
            time_lbl.configure(bg=BG_ELEVATED)
            
        def on_leave(e):
            frame.configure(bg=BG_CARD, highlightbackground=BORDER_SUBTLE)
            details_box.configure(bg=BG_CARD)
            text_lbl.configure(bg=BG_CARD)
            info_row.configure(bg=BG_CARD)
            time_lbl.configure(bg=BG_CARD)
            
        # Bind hover events to widgets to prevent flicker and ensure consistent visual states
        hover_widgets = [frame, details_box, text_lbl, info_row, time_lbl]
        if star_badge:
            hover_widgets.append(star_badge)
            
        for w in hover_widgets:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            
        # Trigger copies when clicking anywhere on the card body
        for w in [frame, details_box, text_lbl]:
            w.bind("<Button-1>", lambda e, t=entry['text']: self._copy_entry(t))

    def _show_context_menu(self, entry):
        # Create standard styled popup menu
        menu = Menu(
            self, 
            tearoff=0, 
            bg="#ffffff", 
            fg=TEXT_PRIMARY, 
            activebackground="#f3ebff", 
            activeforeground="#6b46c1", 
            font=("Saira", 11)
        )
        
        # Star Toggle
        star_text = "★ Remove Favorite" if entry['is_favorite'] else "☆ Add to Favorites"
        menu.add_command(label=star_text, command=lambda: self._toggle_fav(entry['id']))
        
        # Copy
        menu.add_command(label="📋 Copy Clip", command=lambda: self._copy_entry(entry['text']))
        
        # Edit
        menu.add_command(label="✏️ Edit Clip", command=self._on_edit_placeholder)
        
        menu.add_separator()
        
        # Info
        menu.add_command(label="ℹ️ View Clip Info", command=lambda: self._show_info_dialog(entry))
        
        menu.add_separator()
        
        # Delete
        menu.add_command(label="🗑️ Delete Clip", command=lambda: self._delete_entry(entry['id']))
        
        # Display the menu
        menu.post(self.winfo_pointerx(), self.winfo_pointery())

    def _on_edit_placeholder(self):
        messagebox.showinfo("ClipVault", "Edit Clip features are coming soon!")
        
    def _show_info_dialog(self, entry):
        etype = get_entry_type(entry['text'])
        length = len(entry['text'])
        lines = len(entry['text'].split('\n'))
        
        source = entry.get('source_app', 'Unknown')
        title = entry.get('source_title', 'Unknown')
        
        info_msg = (
            f"Type: {etype}\n"
            f"Character Count: {length}\n"
            f"Line Count: {lines}\n"
            f"Copied At: {entry['copied_at']}\n"
            f"Last Active: {entry['last_used_at']}\n"
            f"Source App: {source}\n"
            f"Window Title: {title}\n"
        )
        messagebox.showinfo("Clip Info", info_msg)

    def _delete_entry(self, entry_id):
        self.db.conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        self.db.conn.commit()
        self.refresh()

    def _copy_entry(self, text):
        self.on_copy_callback(text)
        self.db.insert_entry(text)  # Bump timestamp
        self.refresh()

    def _toggle_fav(self, entry_id):
        self.db.toggle_favorite(entry_id)
        self.refresh()
