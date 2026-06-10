import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import os
import sys
import json

MARS_JAR = "Mars4_5.jar"
ASM_FILE = os.path.join(os.path.dirname(__file__), "../backend/blog.asm")

# ════════════════════════════════════════════════════
# PERSISTENT STORAGE
# ════════════════════════════════════════════════════
class DataManager:
    """Handles persistent storage for posts and banned users"""
    
    DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
    POSTS_FILE = os.path.join(DATA_DIR, "posts.json")
    BANNED_FILE = os.path.join(DATA_DIR, "banned.json")
    
    def __init__(self):
        if not os.path.exists(self.DATA_DIR):
            os.makedirs(self.DATA_DIR)
        self._ensure_files()
    
    def _ensure_files(self):
        if not os.path.exists(self.POSTS_FILE):
            with open(self.POSTS_FILE, 'w') as f:
                json.dump([], f)
        if not os.path.exists(self.BANNED_FILE):
            with open(self.BANNED_FILE, 'w') as f:
                json.dump([], f)
    
    def add_post(self, title, content, author):
        try:
            posts = self.get_posts()
            posts.append({"title": title, "content": content, "author": author})
            with open(self.POSTS_FILE, 'w') as f:
                json.dump(posts, f, indent=2)
            return True
        except Exception as e:
            print(f"Error adding post: {e}")
            return False
    
    def get_posts(self):
        try:
            with open(self.POSTS_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def delete_post(self, title):
        try:
            posts = self.get_posts()
            original_count = len(posts)
            posts = [p for p in posts if p["title"] != title]
            if len(posts) < original_count:
                with open(self.POSTS_FILE, 'w') as f:
                    json.dump(posts, f, indent=2)
                return True
            return False
        except Exception as e:
            print(f"Error deleting post: {e}")
            return False
    
    def search_posts(self, keyword):
        posts = self.get_posts()
        keyword_lower = keyword.lower()
        return [p for p in posts if 
                keyword_lower in p["title"].lower() or 
                keyword_lower in p["content"].lower()]
    
    def ban_user(self, username):
        try:
            banned = self.get_banned_users()
            if username not in banned:
                banned.append(username)
                with open(self.BANNED_FILE, 'w') as f:
                    json.dump(banned, f, indent=2)
            return True
        except Exception as e:
            print(f"Error banning user: {e}")
            return False
    
    def unban_user(self, username):
        try:
            banned = self.get_banned_users()
            if username in banned:
                banned.remove(username)
                with open(self.BANNED_FILE, 'w') as f:
                    json.dump(banned, f, indent=2)
            return True
        except Exception as e:
            print(f"Error unbanning user: {e}")
            return False
    
    def get_banned_users(self):
        try:
            with open(self.BANNED_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def is_user_banned(self, username):
        return username in self.get_banned_users()


class MIPSBridge:
    def __init__(self):
        self.process = None
        self.role = 0
        self.username = ""
        self.data_manager = DataManager()
        self._start_mars()

    def _start_mars(self):
        try:
            mars_path = os.path.join(os.path.dirname(__file__), MARS_JAR)
            self.process = subprocess.Popen(
                ["java", "-jar", mars_path, "nc", ASM_FILE],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                encoding='utf-8',
                errors='replace'
            )
            self.process.stdout.readline()
        except Exception as e:
            messagebox.showerror("MARS Error", f"Could not start MARS.\nMake sure {MARS_JAR} is in frontend folder.\n\n{e}")
            sys.exit(1)

    def _write(self, text):
        try:
            self.process.stdin.write(text + "\n")
            self.process.stdin.flush()
        except:
            pass

    def _read(self):
        try:
            return self.process.stdout.readline().strip()
        except:
            return ""

    def login(self, username, password):
        if self.data_manager.is_user_banned(username):
            return False, "BANNED"
        self._write("LOGIN")
        self._write(username)
        self._write(password)
        response = self._read()
        if response == "LOGIN_SUCCESS":
            self.username = username
            self._write("WHOAMI")
            whoami = self._read()
            parts = whoami.split("---")
            if len(parts) == 2:
                try:
                    self.role = int(parts[1].strip())
                except:
                    self.role = 0
            return True, self.role
        elif response == "ACCOUNT_LOCKED":
            return False, "LOCKED"
        else:
            return False, "FAIL"

    def logout(self):
        try:
            self._write("LOGOUT")
        except:
            pass
        self.role = 0
        self.username = ""

    def view_posts(self):
        return self.data_manager.get_posts()

    def create_post(self, title, content):
        return self.data_manager.add_post(title, content, self.username)

    def delete_post(self, title, author):
        posts = self.data_manager.get_posts()
        post = None
        for p in posts:
            if p["title"] == title:
                post = p
                break
        if not post:
            return "NOT_FOUND"
        if self.role != 2 and post["author"] != self.username:
            return "NO_PERMISSION"
        if self.data_manager.delete_post(title):
            return "DELETE_SUCCESS"
        return "FAIL"

    def search_posts(self, keyword):
        results = self.data_manager.search_posts(keyword)
        return [{"title": r["title"], "author": r["author"]} for r in results]

    def ban_user(self, username):
        if self.role != 2:
            return "NO_PERMISSION"
        if username == "admin":
            return "CANNOT_BAN_ADMIN"
        if self.data_manager.ban_user(username):
            return "BAN_SUCCESS"
        return "FAIL"
    
    def unban_user(self, username):
        if self.role != 2:
            return "NO_PERMISSION"
        if self.data_manager.unban_user(username):
            return "UNBAN_SUCCESS"
        return "FAIL"
    
    def get_banned_users(self):
        return self.data_manager.get_banned_users()


def make_glass_frame(parent, bg, border_color, padx=0, pady=0, **kwargs):
    """A frame styled to evoke a frosted glass panel."""
    outer = tk.Frame(parent, bg=border_color, padx=1, pady=1)
    inner = tk.Frame(outer, bg=bg, padx=padx, pady=pady, **kwargs)
    inner.pack(fill="both", expand=True)
    return outer, inner


class GlassEntry(tk.Frame):
    """Entry widget with a glass-style bottom border + subtle bg."""
    def __init__(self, parent, width=30, show=None,
                 bg="#1E1B3A", fg="#E8E4FF", border="#7B6FD4",
                 font=("Segoe UI", 11), **kwargs):
        super().__init__(parent, bg=bg, padx=10, pady=6,
                         highlightthickness=1,
                         highlightbackground=border,
                         highlightcolor="#A98EFF")
        self._entry = tk.Entry(self, width=width, show=show or "",
                               font=font, bg=bg, fg=fg,
                               insertbackground="#A98EFF",
                               relief="flat", bd=0, **kwargs)
        self._entry.pack(fill="x")

    def get(self):          return self._entry.get()
    def delete(self, a, b): return self._entry.delete(a, b)
    def bind(self, *a, **k): return self._entry.bind(*a, **k)
    def focus_set(self):    return self._entry.focus_set()


class GlassButton(tk.Frame):
    """Pill-shaped button with hover glow simulation."""
    def __init__(self, parent, text, command,
                 bg="#6C5CE7", fg="#FFFFFF",
                 hover_bg="#8075F5",
                 font=("Segoe UI", 10, "bold"),
                 padx=18, pady=7, **kwargs):
        super().__init__(parent, bg=bg,
                         highlightthickness=1,
                         highlightbackground="#A98EFF",
                         cursor="hand2", **kwargs)
        self._bg = bg
        self._hover = hover_bg
        self._cmd = command
        self._lbl = tk.Label(self, text=text, font=font,
                             bg=bg, fg=fg,
                             padx=padx, pady=pady, cursor="hand2")
        self._lbl.pack(fill="both")
        for w in (self, self._lbl):
            w.bind("<Enter>",  self._on_enter)
            w.bind("<Leave>",  self._on_leave)
            w.bind("<Button-1>", self._on_click)

    def _on_enter(self, _=None):
        self.config(bg=self._hover, highlightbackground="#C4B5FF")
        self._lbl.config(bg=self._hover)

    def _on_leave(self, _=None):
        self.config(bg=self._bg, highlightbackground="#A98EFF")
        self._lbl.config(bg=self._bg)

    def _on_click(self, _=None):
        if self._cmd:
            self._cmd()


# ════════════════════════════════════════════════════
# MAIN APP
# ════════════════════════════════════════════════════
class BlogApp:
    # ── Glassmorphic palette ──────────────────────
    BG           = "#0D0B1E"   # deep space indigo
    BG2          = "#13102B"   # slightly lighter layer
    GLASS        = "#1E1B3A"   # frosted panel fill
    GLASS_BORDER = "#3D3474"   # glass edge highlight
    GLASS_LIGHT  = "#2B2556"   # lighter glass (cards)
    ACCENT       = "#8B5CF6"   # violet glow
    ACCENT2      = "#6C5CE7"   # button primary
    ACCENT_SOFT  = "#A78BFA"   # violet tint
    PINK         = "#EC4899"   # hot-pink accent (errors/admin)
    TEAL         = "#2DD4BF"   # success teal
    GOLD         = "#F59E0B"   # warning gold
    TEXT         = "#EDE9FE"   # near-white with violet tint
    SUBTEXT      = "#8B7FC8"   # muted lavender
    DIVIDER      = "#2D2860"   # subtle rule

    def __init__(self, root):
        self.root = root
        self.root.title("MIPS Blog System")
        self.root.geometry("960x640")
        self.root.configure(bg=self.BG)
        self.root.resizable(False, False)
        self._draw_bg_orbs()
        self.bridge = MIPSBridge()
        self._build_login_screen()

    # ── Background gradient orbs (canvas underneath) ──
    def _draw_bg_orbs(self):
        self.bg_canvas = tk.Canvas(self.root, bg=self.BG,
                                   highlightthickness=0,
                                   width=960, height=640)
        self.bg_canvas.place(x=0, y=0)
        # Soft violet orb top-left
        self.bg_canvas.create_oval(-120, -120, 340, 340,
                                   fill="#1A0D3D", outline="")
        # Pink orb bottom-right
        self.bg_canvas.create_oval(600, 350, 1060, 800,
                                   fill="#1A0B2E", outline="")
        # Teal micro-orb mid
        self.bg_canvas.create_oval(380, 180, 560, 360,
                                   fill="#0D1F2D", outline="")

    def _clear(self):
        for w in self.root.winfo_children():
            if w is not self.bg_canvas:
                w.destroy()

    # ════════════════════════════════════════════
    # LOGIN SCREEN
    # ════════════════════════════════════════════
    def _build_login_screen(self):
        self._clear()

        # ── Left branding panel (glass card) ─────
        brand_outer = tk.Frame(self.root, bg=self.GLASS_BORDER, padx=1, pady=1)
        brand_outer.place(x=30, y=60, width=360, height=520)

        brand = tk.Frame(brand_outer, bg=self.GLASS)
        brand.pack(fill="both", expand=True)

        # Decorative top stripe
        stripe = tk.Frame(brand, bg=self.ACCENT, height=3)
        stripe.pack(fill="x")

        # Logo area
        logo_frame = tk.Frame(brand, bg=self.GLASS)
        logo_frame.place(relx=0.5, rely=0.3, anchor="center")
        tk.Label(logo_frame, text="◈", font=("Segoe UI", 44),
                 bg=self.GLASS, fg=self.ACCENT_SOFT).pack()
        tk.Label(logo_frame, text="MIPS", font=("Segoe UI", 32, "bold"),
                 bg=self.GLASS, fg=self.TEXT).pack()
        tk.Label(logo_frame, text="BLOG  SYSTEM",
                 font=("Segoe UI", 10, "bold"),
                 bg=self.GLASS, fg=self.SUBTEXT,
                 lettersp=8 if hasattr(tk.Label, 'lettersp') else None).pack(pady=(2,0))

        # Tagline
        tk.Label(brand, text="Powered by MIPS Assembly",
                 font=("Segoe UI", 8), bg=self.GLASS,
                 fg=self.SUBTEXT).place(relx=0.5, rely=0.78, anchor="center")
        tk.Label(brand, text="COA Course Project",
                 font=("Segoe UI", 8, "italic"), bg=self.GLASS,
                 fg=self.DIVIDER).place(relx=0.5, rely=0.84, anchor="center")

        # Bottom accent bar
        tk.Frame(brand, bg=self.DIVIDER, height=1).place(relx=0, rely=0.73, relwidth=1)

        # ── Right login form (glass card) ─────────
        form_outer = tk.Frame(self.root, bg=self.GLASS_BORDER, padx=1, pady=1)
        form_outer.place(x=420, y=60, width=510, height=520)

        form = tk.Frame(form_outer, bg=self.BG2)
        form.pack(fill="both", expand=True)

        tk.Label(form, text="Welcome back",
                 font=("Segoe UI", 22, "bold"),
                 bg=self.BG2, fg=self.TEXT).place(relx=0.1, rely=0.14)
        tk.Label(form, text="Sign in to your account",
                 font=("Segoe UI", 10),
                 bg=self.BG2, fg=self.SUBTEXT).place(relx=0.1, rely=0.24)

        # Divider line
        tk.Frame(form, bg=self.DIVIDER, height=1).place(relx=0.1, rely=0.33, relwidth=0.8)

        # Username
        tk.Label(form, text="USERNAME", font=("Segoe UI", 8, "bold"),
                 bg=self.BG2, fg=self.SUBTEXT).place(relx=0.1, rely=0.39)
        self.entry_user = GlassEntry(form, width=26,
                                     bg=self.GLASS, fg=self.TEXT,
                                     border=self.GLASS_BORDER)
        self.entry_user.place(relx=0.1, rely=0.46, relwidth=0.8)

        # Password
        tk.Label(form, text="PASSWORD", font=("Segoe UI", 8, "bold"),
                 bg=self.BG2, fg=self.SUBTEXT).place(relx=0.1, rely=0.58)
        self.entry_pass = GlassEntry(form, width=26, show="•",
                                     bg=self.GLASS, fg=self.TEXT,
                                     border=self.GLASS_BORDER)
        self.entry_pass.place(relx=0.1, rely=0.65, relwidth=0.8)

        # Error label
        err_label = tk.Label(form, text="", font=("Segoe UI", 9),
                             bg=self.BG2, fg=self.PINK)
        err_label.place(relx=0.1, rely=0.77)

        def do_login():
            user = self.entry_user.get().strip()
            pwd  = self.entry_pass.get()
            if not user or not pwd:
                err_label.config(text="⚠  Enter username and password")
                return
            ok, result = self.bridge.login(user, pwd)
            if ok:
                self._build_dashboard()
            elif result == "BANNED":
                err_label.config(text="⛔  You are banned from this system")
            elif result == "LOCKED":
                err_label.config(text="🔒  Account locked — too many attempts")
            else:
                err_label.config(text="✗  Invalid credentials")

        btn = GlassButton(form, "Sign In", do_login,
                          bg=self.ACCENT2, hover_bg=self.ACCENT,
                          padx=30, pady=9)
        btn.place(relx=0.1, rely=0.84)

        self.entry_user.bind("<Return>", lambda e: do_login())
        self.entry_pass.bind("<Return>", lambda e: do_login())

    # ════════════════════════════════════════════
    # DASHBOARD
    # ════════════════════════════════════════════
    def _build_dashboard(self):
        self._clear()

        # ── Top header bar ────────────────────────
        header = tk.Frame(self.root, bg=self.GLASS, height=56)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        # Left accent stripe
        tk.Frame(header, bg=self.ACCENT, width=3).pack(side="left", fill="y")

        role_text = {1: "User", 2: "Admin", 3: "Guest"}.get(self.bridge.role, "?")
        role_color = {1: self.TEAL, 2: self.PINK, 3: self.GOLD}.get(self.bridge.role, self.SUBTEXT)

        tk.Label(header, text=f"  {self.bridge.username.upper()}",
                 font=("Segoe UI", 12, "bold"),
                 bg=self.GLASS, fg=self.TEXT).pack(side="left", padx=(12,4), pady=14)
        tk.Label(header, text=f"· {role_text}",
                 font=("Segoe UI", 10),
                 bg=self.GLASS, fg=role_color).pack(side="left", pady=14)

        # Right: logout button
        GlassButton(header, "Sign Out", self._do_logout,
                    bg=self.BG2, hover_bg=self.GLASS_LIGHT,
                    padx=14, pady=5).pack(side="right", padx=16, pady=10)

        # ── Sidebar ───────────────────────────────
        self.sidebar = tk.Frame(self.root, bg=self.GLASS, width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Right border of sidebar
        tk.Frame(self.sidebar, bg=self.DIVIDER, width=1).pack(side="right", fill="y")

        tk.Label(self.sidebar, text="MENU",
                 font=("Segoe UI", 8, "bold"),
                 bg=self.GLASS, fg=self.SUBTEXT).pack(anchor="w", padx=20, pady=(20, 8))

        nav_items = [
            ("◉  View Posts",   self._show_view),
            ("✎  Create Post",  self._show_create),
            ("✕  Delete Post",  self._show_delete),
            ("⌕  Search",       self._show_search),
        ]
        for label, cmd in nav_items:
            self._sidebar_btn(label, cmd)

        if self.bridge.role == 2:
            tk.Frame(self.sidebar, bg=self.DIVIDER, height=1).pack(fill="x", padx=20, pady=12)
            tk.Label(self.sidebar, text="ADMIN",
                     font=("Segoe UI", 8, "bold"),
                     bg=self.GLASS, fg=self.PINK).pack(anchor="w", padx=20, pady=(0, 8))
            self._sidebar_btn("⊘  Ban User",    self._show_ban,   accent=self.PINK)
            self._sidebar_btn("◎  Unban User",  self._show_unban, accent=self.TEAL)

        # ── Content area ──────────────────────────
        self.content_area = tk.Frame(self.root, bg=self.BG)
        self.content_area.pack(side="right", fill="both", expand=True)

        self._show_view()

    def _sidebar_btn(self, text, cmd, accent=None):
        color = accent or self.ACCENT_SOFT
        frm = tk.Frame(self.sidebar, bg=self.GLASS, cursor="hand2")
        frm.pack(fill="x", padx=12, pady=2)
        lbl = tk.Label(frm, text=text, font=("Segoe UI", 10),
                       bg=self.GLASS, fg=self.TEXT,
                       padx=12, pady=9, anchor="w", cursor="hand2")
        lbl.pack(fill="x")
        indicator = tk.Frame(frm, bg=self.GLASS, width=3)
        indicator.place(x=0, y=0, height=100)

        def enter(_=None):
            frm.config(bg=self.GLASS_LIGHT)
            lbl.config(bg=self.GLASS_LIGHT, fg=color)
            indicator.config(bg=color)
        def leave(_=None):
            frm.config(bg=self.GLASS)
            lbl.config(bg=self.GLASS, fg=self.TEXT)
            indicator.config(bg=self.GLASS)

        for w in (frm, lbl):
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)
            w.bind("<Button-1>", lambda e, c=cmd: c())

    def _clear_content(self):
        for w in self.content_area.winfo_children():
            w.destroy()

    def _section_title(self, title, subtitle=""):
        hdr = tk.Frame(self.content_area, bg=self.BG)
        hdr.pack(fill="x", padx=24, pady=(22, 4))
        tk.Label(hdr, text=title, font=("Segoe UI", 18, "bold"),
                 bg=self.BG, fg=self.TEXT).pack(anchor="w")
        if subtitle:
            tk.Label(hdr, text=subtitle, font=("Segoe UI", 9),
                     bg=self.BG, fg=self.SUBTEXT).pack(anchor="w")
        tk.Frame(self.content_area, bg=self.DIVIDER, height=1).pack(fill="x", padx=24, pady=(6, 14))

    def _label(self, parent, text, small=False):
        tk.Label(parent, text=text,
                 font=("Segoe UI", 8 if small else 9, "bold"),
                 bg=self.BG, fg=self.SUBTEXT).pack(anchor="w", padx=24,
                                                    pady=(8 if not small else 0, 2))

    # ── VIEW POSTS ─────────────────────────────
    def _show_view(self):
        self._clear_content()
        self._section_title("Posts", "All published entries")

        posts = self.bridge.view_posts()
        if not posts:
            tk.Label(self.content_area, text="No posts yet. Be the first to publish!",
                     font=("Segoe UI", 11), bg=self.BG,
                     fg=self.SUBTEXT).pack(padx=24, pady=30)
            return

        canvas = tk.Canvas(self.content_area, bg=self.BG, highlightthickness=0)
        sb = ttk.Scrollbar(self.content_area, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=self.BG)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(24, 0), pady=4)
        sb.pack(side="right", fill="y", pady=4)

        for post in posts:
            # Glass card
            card_outer = tk.Frame(inner, bg=self.GLASS_BORDER, padx=1, pady=1)
            card_outer.pack(fill="x", pady=5, padx=(0, 16))
            card = tk.Frame(card_outer, bg=self.GLASS_LIGHT, padx=16, pady=12)
            card.pack(fill="both")

            # Accent left bar on card
            tk.Frame(card, bg=self.ACCENT, width=3).pack(side="left", fill="y", padx=(0, 12))

            body = tk.Frame(card, bg=self.GLASS_LIGHT)
            body.pack(side="left", fill="both", expand=True)
            tk.Label(body, text=post["title"],
                     font=("Segoe UI", 12, "bold"),
                     bg=self.GLASS_LIGHT, fg=self.TEXT).pack(anchor="w")
            tk.Label(body, text=post["content"],
                     font=("Segoe UI", 10),
                     bg=self.GLASS_LIGHT, fg=self.SUBTEXT,
                     wraplength=480, justify="left").pack(anchor="w", pady=4)
            tk.Label(body, text=f"@{post['author']}",
                     font=("Segoe UI", 8, "bold"),
                     bg=self.GLASS_LIGHT, fg=self.ACCENT_SOFT).pack(anchor="w")

    # ── CREATE POST ────────────────────────────
    def _show_create(self):
        self._clear_content()
        self._section_title("New Post", "Write and publish an entry")

        self._label(self.content_area, "TITLE")
        entry_title = GlassEntry(self.content_area, width=48,
                                 bg=self.GLASS, fg=self.TEXT,
                                 border=self.GLASS_BORDER)
        entry_title.pack(anchor="w", padx=24, pady=(0, 6))

        self._label(self.content_area, "CONTENT")
        txt_outer = tk.Frame(self.content_area, bg=self.GLASS_BORDER, padx=1, pady=1)
        txt_outer.pack(anchor="w", padx=24, pady=(0, 16))
        txt_content = tk.Text(txt_outer, width=52, height=8,
                              font=("Segoe UI", 11),
                              bg=self.GLASS, fg=self.TEXT,
                              insertbackground=self.ACCENT_SOFT,
                              relief="flat", bd=8,
                              wrap="word",
                              selectbackground=self.ACCENT2)
        txt_content.pack()

        status = tk.Label(self.content_area, text="",
                          font=("Segoe UI", 9), bg=self.BG)
        status.pack(anchor="w", padx=24, pady=(0, 8))

        def submit():
            title   = entry_title.get().strip()
            content = txt_content.get("1.0", "end").strip()
            if not title or not content:
                status.config(text="⚠  Fill in both title and content", fg=self.GOLD)
                return
            ok = self.bridge.create_post(title, content)
            if ok:
                status.config(text="✓  Post published successfully", fg=self.TEAL)
                entry_title.delete(0, "end")
                txt_content.delete("1.0", "end")
            else:
                status.config(text="✗  Permission denied", fg=self.PINK)

        GlassButton(self.content_area, "Publish Post", submit,
                    bg=self.ACCENT2, hover_bg=self.ACCENT,
                    padx=22, pady=9).pack(anchor="w", padx=24)

    # ── DELETE POST ────────────────────────────
    def _show_delete(self):
        self._clear_content()
        self._section_title("Delete Post",
                            "Admin: any post  ·  User: only yours")

        self._label(self.content_area, "POST TITLE")
        entry_title = GlassEntry(self.content_area, width=40,
                                 bg=self.GLASS, fg=self.TEXT,
                                 border=self.GLASS_BORDER)
        entry_title.pack(anchor="w", padx=24, pady=(0, 8))

        hint = ("You have admin rights — you can delete any post."
                if self.bridge.role == 2 else
                "You can only delete posts you authored.")
        tk.Label(self.content_area, text=hint,
                 font=("Segoe UI", 9),
                 bg=self.BG,
                 fg=self.PINK if self.bridge.role == 2 else self.SUBTEXT
                 ).pack(anchor="w", padx=24, pady=(0, 12))

        status = tk.Label(self.content_area, text="",
                          font=("Segoe UI", 9), bg=self.BG)
        status.pack(anchor="w", padx=24, pady=(0, 8))

        def confirm_delete():
            title = entry_title.get().strip()
            if not title:
                status.config(text="⚠  Enter a post title", fg=self.GOLD)
                return
            response = self.bridge.delete_post(title, self.bridge.username)
            if response == "DELETE_SUCCESS":
                status.config(text="✓  Post removed", fg=self.TEAL)
                entry_title.delete(0, "end")
            elif response == "NO_PERMISSION":
                status.config(text="✗  You can only delete your own posts", fg=self.PINK)
            else:
                status.config(text="✗  Post not found", fg=self.PINK)

        GlassButton(self.content_area, "Delete Post", confirm_delete,
                    bg="#7C1D3F", hover_bg=self.PINK,
                    padx=22, pady=9).pack(anchor="w", padx=24)

    # ── SEARCH ────────────────────────────────
    def _show_search(self):
        self._clear_content()
        self._section_title("Search Posts", "Find entries by keyword")

        row = tk.Frame(self.content_area, bg=self.BG)
        row.pack(fill="x", padx=24, pady=(0, 14))

        entry_kw = GlassEntry(row, width=32,
                              bg=self.GLASS, fg=self.TEXT,
                              border=self.GLASS_BORDER)
        entry_kw.pack(side="left", padx=(0, 10))

        results_frame = tk.Frame(self.content_area, bg=self.BG)
        results_frame.pack(fill="both", expand=True, padx=24)

        def search():
            for w in results_frame.winfo_children():
                w.destroy()
            kw = entry_kw.get().strip()
            if not kw:
                return
            results = self.bridge.search_posts(kw)
            if not results:
                tk.Label(results_frame, text="No results found.",
                         font=("Segoe UI", 11), bg=self.BG,
                         fg=self.SUBTEXT).pack(anchor="w", pady=10)
                return
            for r in results:
                card_outer = tk.Frame(results_frame, bg=self.GLASS_BORDER, padx=1, pady=1)
                card_outer.pack(fill="x", pady=4)
                card = tk.Frame(card_outer, bg=self.GLASS_LIGHT, padx=14, pady=10)
                card.pack(fill="both")
                tk.Label(card, text=r["title"],
                         font=("Segoe UI", 11, "bold"),
                         bg=self.GLASS_LIGHT, fg=self.TEXT).pack(anchor="w")
                tk.Label(card, text=f"@{r['author']}",
                         font=("Segoe UI", 9),
                         bg=self.GLASS_LIGHT, fg=self.ACCENT_SOFT).pack(anchor="w")

        GlassButton(row, "Search", search,
                    bg=self.ACCENT2, hover_bg=self.ACCENT,
                    padx=18, pady=7).pack(side="left")
        entry_kw.bind("<Return>", lambda e: search())

    # ── BAN USER ───────────────────────────────
    def _show_ban(self):
        self._clear_content()
        self._section_title("Ban User", "Banned users cannot sign in")

        # Warning banner
        warn_outer = tk.Frame(self.content_area, bg=self.PINK, padx=1, pady=1)
        warn_outer.pack(fill="x", padx=24, pady=(0, 16))
        tk.Label(warn_outer,
                 text="⚠  Banning is immediate and persistent across sessions.",
                 font=("Segoe UI", 9), bg="#3D0A20", fg=self.PINK,
                 padx=12, pady=8).pack(fill="x")

        self._label(self.content_area, "USERNAME TO BAN")
        entry_user = GlassEntry(self.content_area, width=28,
                                bg=self.GLASS, fg=self.TEXT,
                                border=self.GLASS_BORDER)
        entry_user.pack(anchor="w", padx=24, pady=(0, 14))

        status = tk.Label(self.content_area, text="",
                          font=("Segoe UI", 9), bg=self.BG)
        status.pack(anchor="w", padx=24, pady=(0, 8))

        def do_ban():
            uname = entry_user.get().strip()
            if not uname:
                status.config(text="⚠  Enter a username", fg=self.GOLD)
                return
            if uname == "admin":
                status.config(text="✗  Cannot ban the admin account", fg=self.PINK)
                return
            response = self.bridge.ban_user(uname)
            if response == "BAN_SUCCESS":
                status.config(text=f"✓  '{uname}' has been banned", fg=self.TEAL)
                entry_user.delete(0, "end")
            elif response == "NO_PERMISSION":
                status.config(text="✗  Insufficient permissions", fg=self.PINK)
            else:
                status.config(text="✗  User not found", fg=self.PINK)

        GlassButton(self.content_area, "Ban User", do_ban,
                    bg="#7C1D3F", hover_bg=self.PINK,
                    padx=22, pady=9).pack(anchor="w", padx=24)

    # ── UNBAN USER ─────────────────────────────
    def _show_unban(self):
        self._clear_content()
        self._section_title("Banned Users", "Click Unban to restore access")

        banned = self.bridge.get_banned_users()
        if not banned:
            tk.Label(self.content_area, text="No users are currently banned.",
                     font=("Segoe UI", 11), bg=self.BG,
                     fg=self.SUBTEXT).pack(padx=24, pady=20)
            return

        canvas = tk.Canvas(self.content_area, bg=self.BG, highlightthickness=0)
        sb = ttk.Scrollbar(self.content_area, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=self.BG)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(24, 0), pady=4)
        sb.pack(side="right", fill="y", pady=4)

        for user in banned:
            card_outer = tk.Frame(inner, bg=self.GLASS_BORDER, padx=1, pady=1)
            card_outer.pack(fill="x", pady=4, padx=(0, 16))
            card = tk.Frame(card_outer, bg=self.GLASS_LIGHT, padx=14, pady=10)
            card.pack(fill="both")

            tk.Label(card, text=f"🔒  {user}",
                     font=("Segoe UI", 11, "bold"),
                     bg=self.GLASS_LIGHT, fg=self.PINK).pack(side="left")

            GlassButton(card, "Unban", lambda u=user: self._unban_action(u),
                        bg="#0D3D2B", hover_bg=self.TEAL,
                        padx=14, pady=4).pack(side="right")

    def _unban_action(self, username):
        if messagebox.askyesno("Confirm Unban", f"Restore access for '{username}'?"):
            self.bridge.unban_user(username)
            self._show_unban()

    # ── LOGOUT ─────────────────────────────────
    def _do_logout(self):
        self.bridge.logout()
        self._build_login_screen()
       


if __name__ == "__main__":
    root = tk.Tk()
    app = BlogApp(root)
    root.mainloop()