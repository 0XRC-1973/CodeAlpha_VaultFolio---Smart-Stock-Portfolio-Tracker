import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import json
import hashlib
from pathlib import Path
from datetime import datetime

try:
    from PIL import Image, ImageDraw, ImageOps, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# Hardcoded stock prices dictionary (CodeAlpha Task 2 core requirement)
STOCK_PRICES = {
    "AAPL": 180.00,
    "TSLA": 250.00,
    "GOOGL": 140.00,
    "MSFT": 420.00,
    "AMZN": 185.00,
    "NVDA": 135.00,
    "META": 510.00,
    "NFLX": 680.00,
}

STOCK_COLORS = {
    "AAPL": "#0F172A",
    "TSLA": "#EF4444",
    "GOOGL": "#2563EB",
    "MSFT": "#0284C7",
    "AMZN": "#F59E0B",
    "NVDA": "#10B981",
    "META": "#6366F1",
    "NFLX": "#E11D48",
}

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "stockpulse_users.json"
AVATAR_DIR = BASE_DIR / "avatars"


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class StockPulseProApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("StockPulse Pro — Modern Stock Portfolio Tracker")
        self.root.geometry("1040x680")
        self.root.minsize(960, 630)
        self.root.configure(bg="#F8FAFC")

        AVATAR_DIR.mkdir(exist_ok=True)
        self.users_db = self._load_users()
        self.current_user: str | None = None
        self.active_view = "dashboard"  # "dashboard" or "profile"
        self._image_refs: list = []  # Prevent Tkinter PhotoImage garbage collection

        self._setup_styles()
        self._show_auth_screen()

    # ── Persistence Layer ────────────────────────────────────────────────
    def _load_users(self) -> dict:
        if DATA_FILE.exists():
            try:
                return json.loads(DATA_FILE.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass

        default_db = {
            "demo": {
                "password": hash_password("1234"),
                "full_name": "Alex Mercer",
                "email": "alex@stockpulse.io",
                "bio": "Tech & Growth Equity Investor",
                "avatar_path": "",
                "cash_balance": 10000.00,
                "portfolio": {"AAPL": 5, "NVDA": 10},
                "joined": datetime.now().strftime("%d %b %Y"),
            }
        }
        self._save_users(default_db)
        return default_db

    def _save_users(self, db: dict | None = None):
        target = db if db is not None else self.users_db
        DATA_FILE.write_text(json.dumps(target, indent=2), encoding="utf-8")

    # ── Circular Avatar Renderer ─────────────────────────────────────────
    def _create_avatar_widget(self, parent, size: int, bg_parent: str, clickable: bool = True):
        """Renders a crisp circular profile image if set, otherwise a styled initials badge."""
        avatar_rel = self.user_data.get("avatar_path", "")
        avatar_file = (BASE_DIR / avatar_rel) if avatar_rel else None

        if PIL_AVAILABLE and avatar_file and avatar_file.is_file():
            try:
                with Image.open(avatar_file) as opened:
                    img = ImageOps.exif_transpose(opened).convert("RGBA")
                img = ImageOps.fit(img, (size, size), method=Image.Resampling.LANCZOS)

                # Anti-aliased circular mask (4x supersampling for smooth edges)
                mask_scale = 4
                big_mask = Image.new("L", (size * mask_scale, size * mask_scale), 0)
                draw = ImageDraw.Draw(big_mask)
                draw.ellipse((0, 0, size * mask_scale - 1, size * mask_scale - 1), fill=255)
                mask = big_mask.resize((size, size), resample=Image.Resampling.LANCZOS)

                circular = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                circular.paste(img, (0, 0), mask=mask)

                # Subtle emerald ring border
                ring_draw = ImageDraw.Draw(circular)
                ring_draw.ellipse((1, 1, size - 2, size - 2), outline="#10B981", width=2)

                photo = ImageTk.PhotoImage(circular)
                self._image_refs.append(photo)

                lbl = tk.Label(
                    parent,
                    image=photo,
                    bg=bg_parent,
                    bd=0,
                    cursor="hand2" if clickable else "arrow",
                )
                if clickable:
                    lbl.bind("<Button-1>", lambda _: self._switch_view("profile"))
                return lbl
            except Exception:
                pass

        # Fallback: Circular Canvas with User Initials
        canvas = tk.Canvas(
            parent,
            width=size,
            height=size,
            bg=bg_parent,
            highlightthickness=0,
            cursor="hand2" if clickable else "arrow",
        )
        canvas.create_oval(2, 2, size - 2, size - 2, fill="#10B981", outline="#059669", width=1)
        font_sz = max(9, int(size * 0.34))
        canvas.create_text(
            size // 2,
            size // 2,
            text=self._get_initials(),
            fill="#FFFFFF",
            font=("Segoe UI", font_sz, "bold"),
        )
        if clickable:
            canvas.bind("<Button-1>", lambda _: self._switch_view("profile"))
        return canvas

    # ── Styling ──────────────────────────────────────────────────────────
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Modern.Treeview",
            background="#FFFFFF",
            foreground="#0F172A",
            fieldbackground="#FFFFFF",
            rowheight=36,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "Modern.Treeview.Heading",
            background="#F1F5F9",
            foreground="#475569",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(10, 9),
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", "#EFF6FF")],
            foreground=[("selected", "#1D4ED8")],
        )
        style.configure(
            "TCombobox",
            fieldbackground="#FFFFFF",
            background="#FFFFFF",
            foreground="#0F172A",
            padding=6,
        )

    def _clear_root(self):
        self._image_refs.clear()
        for widget in self.root.winfo_children():
            widget.destroy()

    # ═════════════════════════════════════════════════════════════════════
    # 1. MODERN SPLIT-SCREEN AUTH (LOGIN & SIGN UP)
    # ═════════════════════════════════════════════════════════════════════
    def _show_auth_screen(self, mode: str = "login"):
        self._clear_root()
        self.auth_mode = mode

        container = tk.Frame(self.root, bg="#F8FAFC")
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=5)
        container.columnconfigure(1, weight=6)
        container.rowconfigure(0, weight=1)

        # Left Brand Hero Panel
        left = tk.Frame(container, bg="#0F172A", padx=42, pady=48)
        left.grid(row=0, column=0, sticky="nsew")

        tk.Label(
            left, text="📈 StockPulse", font=("Segoe UI", 22, "bold"), bg="#0F172A", fg="#FFFFFF"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="PORTFOLIO INTELLIGENCE",
            font=("Segoe UI", 9, "bold"),
            bg="#0F172A",
            fg="#34D399",
        ).pack(anchor="w", pady=(2, 28))

        tk.Label(
            left,
            text="Track your equity\ninvestments with\nclarity & speed.",
            font=("Segoe UI", 24, "bold"),
            bg="#0F172A",
            fg="#F8FAFC",
            justify="left",
        ).pack(anchor="w", pady=(0, 18))

        tk.Label(
            left,
            text="Manage holdings across top tech tickers, customize your investor profile with a photo avatar, and export CSV/TXT reports.",
            font=("Segoe UI", 10),
            bg="#0F172A",
            fg="#94A3B8",
            wraplength=330,
            justify="left",
        ).pack(anchor="w", pady=(0, 32))

        features = [
            "✓  Real-time portfolio & net worth valuation",
            "✓  Visual stock weight allocation bar",
            "✓  Custom profile picture & investor wallet",
            "✓  One-click .CSV & .TXT financial export",
        ]
        for feat in features:
            tk.Label(
                left, text=feat, font=("Segoe UI", 10), bg="#0F172A", fg="#CBD5E1"
            ).pack(anchor="w", pady=4)

        tk.Label(
            left,
            text="Demo Login  →  Username: demo  |  Pass: 1234",
            font=("Consolas", 9),
            bg="#1E293B",
            fg="#34D399",
            padx=12,
            pady=8,
        ).pack(side="bottom", anchor="w", fill="x")

        # Right Form Card
        right = tk.Frame(container, bg="#F8FAFC")
        right.grid(row=0, column=1, sticky="nsew")

        card = tk.Frame(
            right, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=38, pady=34
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=410)

        heading = "Welcome back" if mode == "login" else "Create your account"
        sub = (
            "Sign in to access your saved stock portfolio."
            if mode == "login"
            else "Set up your investor profile in seconds."
        )

        tk.Label(card, text=heading, font=("Segoe UI", 18, "bold"), bg="#FFFFFF", fg="#0F172A").pack(anchor="w")
        tk.Label(card, text=sub, font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B").pack(
            anchor="w", pady=(2, 20)
        )

        self.auth_fullname_var = tk.StringVar()
        self.auth_email_var = tk.StringVar()
        self.auth_user_var = tk.StringVar(value="demo" if mode == "login" else "")
        self.auth_pass_var = tk.StringVar(value="1234" if mode == "login" else "")

        if mode == "signup":
            self._build_input(card, "Full Name", self.auth_fullname_var)
            self._build_input(card, "Email Address", self.auth_email_var)

        self._build_input(card, "Username", self.auth_user_var)

        # Password with Show/Hide Toggle
        tk.Label(card, text="Password", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#334155").pack(
            anchor="w", pady=(6, 4)
        )
        pass_wrap = tk.Frame(card, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1)
        pass_wrap.pack(fill="x", pady=(0, 18))

        self.show_pass = False
        self.pass_entry = tk.Entry(
            pass_wrap,
            textvariable=self.auth_pass_var,
            show="•",
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg="#0F172A",
            relief="flat",
        )
        self.pass_entry.pack(side="left", fill="x", expand=True, padx=10, pady=8)
        self.pass_entry.bind("<Return>", lambda _: self._handle_auth_submit())

        self.eye_btn = tk.Button(
            pass_wrap,
            text="Show",
            font=("Segoe UI", 8, "bold"),
            bg="#F1F5F9",
            fg="#475569",
            relief="flat",
            cursor="hand2",
            padx=8,
            command=self._toggle_password,
        )
        self.eye_btn.pack(side="right", padx=6, pady=4)

        btn_text = "Sign In  →" if mode == "login" else "Create Account  →"
        tk.Button(
            card,
            text=btn_text,
            font=("Segoe UI", 10, "bold"),
            bg="#10B981",
            fg="#FFFFFF",
            activebackground="#059669",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            pady=10,
            command=self._handle_auth_submit,
        ).pack(fill="x", pady=(0, 14))

        switch_row = tk.Frame(card, bg="#FFFFFF")
        switch_row.pack()
        prompt_txt = "New to StockPulse?" if mode == "login" else "Already have an account?"
        link_txt = "Create an account" if mode == "login" else "Sign in instead"
        next_mode = "signup" if mode == "login" else "login"

        tk.Label(switch_row, text=prompt_txt, font=("Segoe UI", 9), bg="#FFFFFF", fg="#64748B").pack(side="left")
        tk.Button(
            switch_row,
            text=link_txt,
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#059669",
            activebackground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            command=lambda: self._show_auth_screen(next_mode),
        ).pack(side="left", padx=(4, 0))

    def _build_input(self, parent, label: str, var: tk.StringVar):
        tk.Label(parent, text=label, font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#334155").pack(
            anchor="w", pady=(6, 4)
        )
        entry = tk.Entry(
            parent,
            textvariable=var,
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg="#0F172A",
            relief="solid",
            bd=0,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            highlightcolor="#10B981",
        )
        entry.pack(fill="x", ipady=7, pady=(0, 6))

    def _toggle_password(self):
        self.show_pass = not self.show_pass
        self.pass_entry.config(show="" if self.show_pass else "•")
        self.eye_btn.config(text="Hide" if self.show_pass else "Show")

    def _handle_auth_submit(self):
        username = self.auth_user_var.get().strip().lower()
        password = self.auth_pass_var.get().strip()

        if not username or not password:
            messagebox.showwarning("Missing Fields", "Please enter both username and password.")
            return

        if self.auth_mode == "login":
            user = self.users_db.get(username)
            if not user or user["password"] != hash_password(password):
                messagebox.showerror("Login Failed", "Invalid username or password.")
                return
            self.current_user = username
            self.active_view = "dashboard"
            self._build_main_shell()
        else:
            full_name = self.auth_fullname_var.get().strip() or username.title()
            email = self.auth_email_var.get().strip() or f"{username}@stockpulse.io"
            if username in self.users_db:
                messagebox.showwarning("Username Taken", "That username already exists. Try another one.")
                return
            if len(password) < 4:
                messagebox.showwarning("Weak Password", "Password must be at least 4 characters.")
                return

            self.users_db[username] = {
                "password": hash_password(password),
                "full_name": full_name,
                "email": email,
                "bio": "Retail Equity Investor",
                "avatar_path": "",
                "cash_balance": 10000.00,
                "portfolio": {},
                "joined": datetime.now().strftime("%d %b %Y"),
            }
            self._save_users()
            self.current_user = username
            self.active_view = "dashboard"
            self._build_main_shell()

    # ═════════════════════════════════════════════════════════════════════
    # 2. MAIN APP SHELL (TOP NAVBAR + DASHBOARD / PROFILE SWITCHER)
    # ═════════════════════════════════════════════════════════════════════
    @property
    def user_data(self) -> dict:
        return self.users_db[self.current_user]

    def _get_initials(self) -> str:
        parts = self.user_data["full_name"].split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return self.user_data["full_name"][:2].upper()

    def _build_main_shell(self):
        self._clear_root()

        navbar = tk.Frame(
            self.root, bg="#FFFFFF", height=66, highlightbackground="#E2E8F0", highlightthickness=1
        )
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)

        brand = tk.Frame(navbar, bg="#FFFFFF")
        brand.pack(side="left", padx=24)
        tk.Label(
            brand, text="📈 StockPulse", font=("Segoe UI", 15, "bold"), bg="#FFFFFF", fg="#0F172A"
        ).pack(side="left")

        # Navigation Pills
        nav_tabs = tk.Frame(navbar, bg="#F1F5F9", padx=4, pady=4)
        nav_tabs.pack(side="left", padx=28)

        dash_bg = "#FFFFFF" if self.active_view == "dashboard" else "#F1F5F9"
        dash_fg = "#0F172A" if self.active_view == "dashboard" else "#64748B"
        tk.Button(
            nav_tabs,
            text="Dashboard",
            font=("Segoe UI", 9, "bold"),
            bg=dash_bg,
            fg=dash_fg,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=5,
            command=lambda: self._switch_view("dashboard"),
        ).pack(side="left")

        prof_bg = "#FFFFFF" if self.active_view == "profile" else "#F1F5F9"
        prof_fg = "#0F172A" if self.active_view == "profile" else "#64748B"
        tk.Button(
            nav_tabs,
            text="My Profile",
            font=("Segoe UI", 9, "bold"),
            bg=prof_bg,
            fg=prof_fg,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=5,
            command=lambda: self._switch_view("profile"),
        ).pack(side="left", padx=(4, 0))

        # Right Circular Avatar + Name + Logout
        right_controls = tk.Frame(navbar, bg="#FFFFFF")
        right_controls.pack(side="right", padx=24)

        avatar_widget = self._create_avatar_widget(right_controls, size=34, bg_parent="#FFFFFF", clickable=True)
        avatar_widget.pack(side="left")

        user_lbl = tk.Label(
            right_controls,
            text=f"  {self.user_data['full_name']}  ",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#0F172A",
            cursor="hand2",
        )
        user_lbl.pack(side="left")
        user_lbl.bind("<Button-1>", lambda _: self._switch_view("profile"))

        tk.Button(
            right_controls,
            text="Logout",
            font=("Segoe UI", 9, "bold"),
            bg="#FEF2F2",
            fg="#DC2626",
            activebackground="#FEE2E2",
            activeforeground="#B91C1C",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=5,
            command=self._logout,
        ).pack(side="left", padx=(8, 0))

        self.body = tk.Frame(self.root, bg="#F8FAFC")
        self.body.pack(fill="both", expand=True, padx=24, pady=18)

        if self.active_view == "dashboard":
            self._render_dashboard()
        else:
            self._render_profile()

    def _switch_view(self, view: str):
        self.active_view = view
        self._build_main_shell()

    def _logout(self):
        if messagebox.askyesno("Logout", f"Sign out of {self.user_data['full_name']}'s account?"):
            self.current_user = None
            self._show_auth_screen("login")

    # ═════════════════════════════════════════════════════════════════════
    # 3. PORTFOLIO DASHBOARD VIEW
    # ═════════════════════════════════════════════════════════════════════
    def _render_dashboard(self):
        cards = tk.Frame(self.body, bg="#F8FAFC")
        cards.pack(fill="x", pady=(0, 14))
        cards.columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi")

        self.kpi_invested = tk.StringVar()
        self.kpi_cash = tk.StringVar()
        self.kpi_networth = tk.StringVar()
        self.kpi_positions = tk.StringVar()

        self._kpi_card(cards, 0, "PORTFOLIO VALUE", self.kpi_invested, "#059669", (0, 6))
        self._kpi_card(cards, 1, "AVAILABLE CASH", self.kpi_cash, "#0284C7", (6, 6))
        self._kpi_card(cards, 2, "TOTAL NET WORTH", self.kpi_networth, "#0F172A", (6, 6))
        self._kpi_card(cards, 3, "ACTIVE POSITIONS", self.kpi_positions, "#6366F1", (6, 0))

        # Visual Allocation Bar
        alloc_card = tk.Frame(
            self.body, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=16, pady=10
        )
        alloc_card.pack(fill="x", pady=(0, 14))

        alloc_top = tk.Frame(alloc_card, bg="#FFFFFF")
        alloc_top.pack(fill="x", pady=(0, 6))
        tk.Label(
            alloc_top, text="PORTFOLIO ALLOCATION", font=("Segoe UI", 8, "bold"), bg="#FFFFFF", fg="#64748B"
        ).pack(side="left")

        self.alloc_legend = tk.Label(
            alloc_top, text="", font=("Segoe UI", 8, "bold"), bg="#FFFFFF", fg="#334155"
        )
        self.alloc_legend.pack(side="right")

        self.alloc_canvas = tk.Canvas(alloc_card, height=12, bg="#F1F5F9", highlightthickness=0)
        self.alloc_canvas.pack(fill="x")
        self.alloc_canvas.bind("<Configure>", lambda _: self._draw_allocation_bar())

        workspace = tk.Frame(self.body, bg="#F8FAFC")
        workspace.pack(fill="both", expand=True)
        workspace.columnconfigure(0, weight=2)
        workspace.columnconfigure(1, weight=3)
        workspace.rowconfigure(0, weight=1)

        # Left Panel: Buy Stock
        left = tk.Frame(
            workspace, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=18, pady=16
        )
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(
            left, text="Add / Buy Stock", font=("Segoe UI", 12, "bold"), bg="#FFFFFF", fg="#0F172A"
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(left, text="Select Ticker", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#475569").pack(
            anchor="w"
        )
        self.stock_var = tk.StringVar(value="AAPL")
        combo = ttk.Combobox(
            left, textvariable=self.stock_var, values=list(STOCK_PRICES.keys()), font=("Segoe UI", 10)
        )
        combo.pack(fill="x", pady=(4, 8))
        combo.bind("<<ComboboxSelected>>", self._update_price_preview)
        combo.bind("<KeyRelease>", self._update_price_preview)

        self.price_preview = tk.Label(
            left,
            text="Unit Price: $180.00",
            font=("Segoe UI", 9, "bold"),
            bg="#ECFDF5",
            fg="#059669",
            anchor="w",
            padx=10,
            pady=6,
        )
        self.price_preview.pack(fill="x", pady=(0, 10))

        tk.Label(left, text="Share Quantity", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#475569").pack(
            anchor="w"
        )
        self.qty_var = tk.StringVar(value="1")
        qty_entry = tk.Entry(
            left,
            textvariable=self.qty_var,
            font=("Segoe UI", 11),
            bg="#FFFFFF",
            fg="#0F172A",
            relief="solid",
            bd=0,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            highlightcolor="#10B981",
        )
        qty_entry.pack(fill="x", ipady=6, pady=(4, 12))
        qty_entry.bind("<Return>", lambda _: self._add_stock())

        tk.Button(
            left,
            text="+ Add to Portfolio",
            font=("Segoe UI", 10, "bold"),
            bg="#10B981",
            fg="#FFFFFF",
            activebackground="#059669",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            pady=9,
            command=self._add_stock,
        ).pack(fill="x", pady=(0, 14))

        tk.Frame(left, bg="#E2E8F0", height=1).pack(fill="x", pady=(0, 8))
        tk.Label(
            left, text="Market Reference Prices", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#475569"
        ).pack(anchor="w", pady=(0, 6))

        grid_box = tk.Frame(left, bg="#F8FAFC", padx=10, pady=8)
        grid_box.pack(fill="both", expand=True)
        for idx, (sym, prc) in enumerate(STOCK_PRICES.items()):
            r, c = divmod(idx, 2)
            grid_box.columnconfigure(c, weight=1)
            tk.Label(
                grid_box,
                text=f"{sym}: ${prc:,.0f}",
                font=("Consolas", 9, "bold"),
                bg="#F8FAFC",
                fg="#334155",
                anchor="w",
            ).grid(row=r, column=c, sticky="w", padx=4, pady=2)

        # Right Panel: Holdings Table
        right = tk.Frame(
            workspace, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=18, pady=16
        )
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        top_bar = tk.Frame(right, bg="#FFFFFF")
        top_bar.pack(fill="x", pady=(0, 10))
        tk.Label(
            top_bar, text="Your Stock Holdings", font=("Segoe UI", 12, "bold"), bg="#FFFFFF", fg="#0F172A"
        ).pack(side="left")

        tk.Button(
            top_bar,
            text="Sell / Remove Selected",
            font=("Segoe UI", 9, "bold"),
            bg="#FEF2F2",
            fg="#DC2626",
            activebackground="#FEE2E2",
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=4,
            command=self._remove_selected,
        ).pack(side="right")

        tbl_frame = tk.Frame(right, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1)
        tbl_frame.pack(fill="both", expand=True)

        cols = ("symbol", "price", "qty", "weight", "total")
        self.tree = ttk.Treeview(tbl_frame, columns=cols, show="headings", style="Modern.Treeview")
        self.tree.heading("symbol", text="TICKER")
        self.tree.heading("price", text="PRICE ($)")
        self.tree.heading("qty", text="SHARES")
        self.tree.heading("weight", text="WEIGHT")
        self.tree.heading("total", text="VALUE ($)")

        self.tree.column("symbol", width=90, anchor="w")
        self.tree.column("price", width=100, anchor="e")
        self.tree.column("qty", width=75, anchor="center")
        self.tree.column("weight", width=85, anchor="center")
        self.tree.column("total", width=125, anchor="e")

        sb = ttk.Scrollbar(tbl_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        footer = tk.Frame(right, bg="#FFFFFF")
        footer.pack(fill="x", pady=(12, 0))

        tk.Button(
            footer,
            text="Clear All",
            font=("Segoe UI", 9, "bold"),
            bg="#F1F5F9",
            fg="#475569",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=7,
            command=self._clear_all,
        ).pack(side="left")

        tk.Button(
            footer,
            text="Export .TXT",
            font=("Segoe UI", 9, "bold"),
            bg="#EFF6FF",
            fg="#1D4ED8",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=7,
            command=lambda: self._export("txt"),
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            footer,
            text="Export .CSV",
            font=("Segoe UI", 9, "bold"),
            bg="#0F172A",
            fg="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=7,
            command=lambda: self._export("csv"),
        ).pack(side="right")

        self._refresh_dashboard()

    def _kpi_card(self, parent, col: int, title: str, var: tk.StringVar, color: str, pad: tuple):
        card = tk.Frame(
            parent, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=14, pady=10
        )
        card.grid(row=0, column=col, sticky="ew", padx=pad)
        tk.Label(card, text=title, font=("Segoe UI", 8, "bold"), bg="#FFFFFF", fg="#64748B").pack(anchor="w")
        tk.Label(card, textvariable=var, font=("Segoe UI", 16, "bold"), bg="#FFFFFF", fg=color).pack(
            anchor="w", pady=(3, 0)
        )

    def _update_price_preview(self, _event=None):
        sym = self.stock_var.get().strip().upper()
        if sym in STOCK_PRICES:
            self.price_preview.config(
                text=f"Unit Price: ${STOCK_PRICES[sym]:,.2f}", bg="#ECFDF5", fg="#059669"
            )
        else:
            self.price_preview.config(text="Invalid Ticker Symbol", bg="#FEF2F2", fg="#DC2626")

    def _add_stock(self):
        sym = self.stock_var.get().strip().upper()
        if sym not in STOCK_PRICES:
            messagebox.showwarning("Invalid Stock", f"Choose a valid ticker: {', '.join(STOCK_PRICES.keys())}")
            return

        try:
            qty = int(self.qty_var.get().strip())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Quantity", "Enter a positive whole number of shares.")
            return

        cost = STOCK_PRICES[sym] * qty
        cash = self.user_data["cash_balance"]
        if cost > cash:
            messagebox.showwarning(
                "Insufficient Cash Balance",
                f"Order cost (${cost:,.2f}) exceeds available cash (${cash:,.2f}).\n"
                "You can top up your balance in 'My Profile'.",
            )
            return

        self.user_data["cash_balance"] = round(cash - cost, 2)
        portfolio = self.user_data["portfolio"]
        portfolio[sym] = portfolio.get(sym, 0) + qty
        self._save_users()

        self.qty_var.set("1")
        self._refresh_dashboard()

    def _remove_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select Row", "Select a stock row first to sell/remove.")
            return

        sym = self.tree.item(sel[0], "values")[0]
        portfolio = self.user_data["portfolio"]
        if sym in portfolio:
            refund = STOCK_PRICES[sym] * portfolio[sym]
            self.user_data["cash_balance"] = round(self.user_data["cash_balance"] + refund, 2)
            del portfolio[sym]
            self._save_users()
            self._refresh_dashboard()

    def _clear_all(self):
        portfolio = self.user_data["portfolio"]
        if not portfolio:
            return
        if messagebox.askyesno("Liquidate All", "Sell all holdings and return value to Available Cash?"):
            refund = sum(STOCK_PRICES[s] * q for s, q in portfolio.items())
            self.user_data["cash_balance"] = round(self.user_data["cash_balance"] + refund, 2)
            portfolio.clear()
            self._save_users()
            self._refresh_dashboard()

    def _refresh_dashboard(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        portfolio = self.user_data["portfolio"]
        invested = sum(STOCK_PRICES[s] * q for s, q in portfolio.items())
        cash = self.user_data["cash_balance"]

        for sym, qty in portfolio.items():
            price = STOCK_PRICES[sym]
            val = price * qty
            weight = (val / invested * 100) if invested > 0 else 0
            self.tree.insert(
                "", "end", values=(sym, f"${price:,.2f}", qty, f"{weight:.1f}%", f"${val:,.2f}")
            )

        self.kpi_invested.set(f"${invested:,.2f}")
        self.kpi_cash.set(f"${cash:,.2f}")
        self.kpi_networth.set(f"${invested + cash:,.2f}")
        self.kpi_positions.set(f"{len(portfolio)} Stocks")
        self._draw_allocation_bar()

    def _draw_allocation_bar(self):
        self.alloc_canvas.delete("all")
        width = self.alloc_canvas.winfo_width()
        if width <= 1:
            return

        portfolio = self.user_data["portfolio"]
        invested = sum(STOCK_PRICES[s] * q for s, q in portfolio.items())
        if invested <= 0:
            self.alloc_legend.config(text="No active holdings yet")
            return

        x = 0
        legend_parts = []
        for sym, qty in portfolio.items():
            val = STOCK_PRICES[sym] * qty
            pct = val / invested
            seg_w = width * pct
            color = STOCK_COLORS.get(sym, "#10B981")
            self.alloc_canvas.create_rectangle(x, 0, x + seg_w, 12, fill=color, outline="")
            x += seg_w
            legend_parts.append(f"■ {sym} {pct * 100:.0f}%")

        self.alloc_legend.config(text="   ".join(legend_parts))

    def _export(self, fmt: str):
        portfolio = self.user_data["portfolio"]
        if not portfolio:
            messagebox.showwarning("Empty Portfolio", "Add stocks before exporting.")
            return

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = filedialog.asksaveasfilename(
            defaultextension=f".{fmt}",
            initialfile=f"{self.current_user}_portfolio_{ts}.{fmt}",
            filetypes=[(f"{fmt.upper()} Files", f"*.{fmt}")],
        )
        if not path:
            return

        invested = sum(STOCK_PRICES[s] * q for s, q in portfolio.items())
        if fmt == "csv":
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Investor", self.user_data["full_name"], "Email", self.user_data["email"]])
                w.writerow([])
                w.writerow(["Stock", "Unit Price ($)", "Shares", "Investment ($)"])
                for s, q in portfolio.items():
                    w.writerow([s, f"{STOCK_PRICES[s]:.2f}", q, f"{STOCK_PRICES[s] * q:.2f}"])
                w.writerow([])
                w.writerow(["TOTAL PORTFOLIO VALUE", "", "", f"{invested:.2f}"])
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write("====================================================\n")
                f.write("         STOCKPULSE PRO — PORTFOLIO STATEMENT       \n")
                f.write(f"  Investor : {self.user_data['full_name']} (@{self.current_user})\n")
                f.write(f"  Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}\n")
                f.write("====================================================\n\n")
                f.write(f"{'TICKER':<10} {'PRICE ($)':>12} {'SHARES':>10} {'VALUE ($)':>16}\n")
                f.write("-" * 52 + "\n")
                for s, q in portfolio.items():
                    f.write(f"{s:<10} {STOCK_PRICES[s]:>12,.2f} {q:>10} {STOCK_PRICES[s] * q:>16,.2f}\n")
                f.write("-" * 52 + "\n")
                f.write(f"{'TOTAL INVESTMENT VALUE:':<34} ${invested:>15,.2f}\n")
                f.write("====================================================\n")

        messagebox.showinfo("Export Complete", f"Saved report to:\n{path}")

    # ═════════════════════════════════════════════════════════════════════
    # 4. MODERN USER PROFILE, PHOTO UPLOAD & WALLET SETTINGS VIEW
    # ═════════════════════════════════════════════════════════════════════
    def _render_profile(self):
        wrap = tk.Frame(self.body, bg="#F8FAFC")
        wrap.pack(fill="both", expand=True)
        wrap.columnconfigure(0, weight=2)
        wrap.columnconfigure(1, weight=3)
        wrap.rowconfigure(0, weight=1)

        # Left Profile Identity Card
        id_card = tk.Frame(
            wrap, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=28, pady=22
        )
        id_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Circular Profile Picture (104x104)
        avatar_big = self._create_avatar_widget(id_card, size=104, bg_parent="#FFFFFF", clickable=False)
        avatar_big.pack(pady=(4, 10))

        # Upload / Rotate / Remove Photo Buttons
        photo_btns = tk.Frame(id_card, bg="#FFFFFF")
        photo_btns.pack(pady=(0, 12))

        tk.Button(
            photo_btns,
            text="📷 Upload Photo",
            font=("Segoe UI", 8, "bold"),
            bg="#EFF6FF",
            fg="#1D4ED8",
            activebackground="#DBEAFE",
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=4,
            command=self._upload_avatar,
        ).pack(side="left")

        if self.user_data.get("avatar_path"):
            tk.Button(
                photo_btns,
                text="↻ Rotate",
                font=("Segoe UI", 8, "bold"),
                bg="#F1F5F9",
                fg="#334155",
                activebackground="#E2E8F0",
                relief="flat",
                cursor="hand2",
                padx=8,
                pady=4,
                command=self._rotate_avatar,
            ).pack(side="left", padx=(6, 0))

            tk.Button(
                photo_btns,
                text="Remove",
                font=("Segoe UI", 8, "bold"),
                bg="#FEF2F2",
                fg="#DC2626",
                activebackground="#FEE2E2",
                relief="flat",
                cursor="hand2",
                padx=8,
                pady=4,
                command=self._remove_avatar,
            ).pack(side="left", padx=(6, 0))

        tk.Label(
            id_card,
            text=self.user_data["full_name"],
            font=("Segoe UI", 16, "bold"),
            bg="#FFFFFF",
            fg="#0F172A",
        ).pack()

        tk.Label(
            id_card,
            text=f"@{self.current_user}  •  {self.user_data['email']}",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#64748B",
        ).pack(pady=(2, 8))

        tk.Label(
            id_card,
            text=self.user_data["bio"],
            font=("Segoe UI", 9, "bold"),
            bg="#ECFDF5",
            fg="#059669",
            padx=12,
            pady=5,
        ).pack(pady=(0, 14))

        tk.Frame(id_card, bg="#E2E8F0", height=1).pack(fill="x", pady=8)

        invested = sum(STOCK_PRICES[s] * q for s, q in self.user_data["portfolio"].items())
        stats = [
            ("Member Since", self.user_data["joined"]),
            ("Available Cash", f"${self.user_data['cash_balance']:,.2f}"),
            ("Invested Equity", f"${invested:,.2f}"),
            ("Total Net Worth", f"${invested + self.user_data['cash_balance']:,.2f}"),
        ]
        for lbl, val in stats:
            row = tk.Frame(id_card, bg="#FFFFFF")
            row.pack(fill="x", pady=4)
            tk.Label(row, text=lbl, font=("Segoe UI", 9), bg="#FFFFFF", fg="#64748B").pack(side="left")
            tk.Label(row, text=val, font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#0F172A").pack(
                side="right"
            )

        # Right Edit Profile & Top-Up Wallet Card
        edit_card = tk.Frame(
            wrap, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=28, pady=24
        )
        edit_card.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        tk.Label(
            edit_card,
            text="Account & Wallet Settings",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#0F172A",
        ).pack(anchor="w", pady=(0, 14))

        self.prof_name_var = tk.StringVar(value=self.user_data["full_name"])
        self.prof_email_var = tk.StringVar(value=self.user_data["email"])
        self.prof_bio_var = tk.StringVar(value=self.user_data["bio"])
        self.topup_var = tk.StringVar(value="5000")

        self._build_input(edit_card, "Display Name", self.prof_name_var)
        self._build_input(edit_card, "Email Address", self.prof_email_var)
        self._build_input(edit_card, "Investor Tag / Bio", self.prof_bio_var)

        tk.Button(
            edit_card,
            text="Save Profile Changes",
            font=("Segoe UI", 10, "bold"),
            bg="#0F172A",
            fg="#FFFFFF",
            relief="flat",
            cursor="hand2",
            pady=9,
            command=self._save_profile_updates,
        ).pack(fill="x", pady=(10, 20))

        tk.Frame(edit_card, bg="#E2E8F0", height=1).pack(fill="x", pady=(0, 14))

        tk.Label(
            edit_card,
            text="Virtual Cash Top-Up ($)",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#0F172A",
        ).pack(anchor="w", pady=(0, 6))

        topup_row = tk.Frame(edit_card, bg="#FFFFFF")
        topup_row.pack(fill="x")

        tk.Entry(
            topup_row,
            textvariable=self.topup_var,
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg="#0F172A",
            relief="solid",
            bd=0,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
        ).pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))

        tk.Button(
            topup_row,
            text="+ Add Funds",
            font=("Segoe UI", 9, "bold"),
            bg="#10B981",
            fg="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=8,
            command=self._add_funds,
        ).pack(side="right")

    def _upload_avatar(self):
        if not PIL_AVAILABLE:
            messagebox.showwarning(
                "Pillow Required",
                "Run 'pip install pillow' in your terminal to enable profile picture cropping.",
            )
            return

        file_path = filedialog.askopenfilename(
            title="Choose Profile Picture",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp *.bmp")],
        )
        if not file_path:
            return

        try:
            with Image.open(file_path) as raw_img:
                # Fix sideways/rotated phone photos using EXIF orientation metadata
                src = ImageOps.exif_transpose(raw_img).convert("RGBA")

            # Center-crop & resize to 256x256 PNG
            src = ImageOps.fit(src, (256, 256), method=Image.Resampling.LANCZOS)
            dest_rel = f"avatars/{self.current_user}_avatar.png"
            src.save(BASE_DIR / dest_rel, format="PNG")

            self.user_data["avatar_path"] = dest_rel
            self._save_users()
            self._build_main_shell()
        except Exception as exc:
            messagebox.showerror("Upload Failed", f"Could not load image:\n{exc}")

    def _rotate_avatar(self):
        rel = self.user_data.get("avatar_path", "")
        if not (PIL_AVAILABLE and rel):
            return
        avatar_file = BASE_DIR / rel
        if not avatar_file.is_file():
            return
        try:
            with Image.open(avatar_file) as img:
                rotated = img.rotate(-90, expand=True)
            rotated.save(avatar_file, format="PNG")
            self._build_main_shell()
        except Exception as exc:
            messagebox.showerror("Rotate Failed", f"Could not rotate image:\n{exc}")

    def _remove_avatar(self):
        rel = self.user_data.get("avatar_path", "")
        if rel:
            old_file = BASE_DIR / rel
            if old_file.exists():
                try:
                    old_file.unlink()
                except OSError:
                    pass
        self.user_data["avatar_path"] = ""
        self._save_users()
        self._build_main_shell()

    def _save_profile_updates(self):
        self.user_data["full_name"] = self.prof_name_var.get().strip() or self.user_data["full_name"]
        self.user_data["email"] = self.prof_email_var.get().strip() or self.user_data["email"]
        self.user_data["bio"] = self.prof_bio_var.get().strip() or self.user_data["bio"]
        self._save_users()
        messagebox.showinfo("Profile Updated", "Your profile details have been saved.")
        self._build_main_shell()

    def _add_funds(self):
        try:
            amt = float(self.topup_var.get().strip())
            if amt <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Amount", "Enter a positive dollar amount.")
            return

        self.user_data["cash_balance"] = round(self.user_data["cash_balance"] + amt, 2)
        self._save_users()
        messagebox.showinfo("Funds Added", f"${amt:,.2f} added to your virtual cash balance!")
        self._build_main_shell()


if __name__ == "__main__":
    root = tk.Tk()
    StockPulseProApp(root)
    root.mainloop()