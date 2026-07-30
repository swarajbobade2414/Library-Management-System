"""
📚 Modern Library Management System (CustomTkinter GUI)
Built with Python 3, CustomTkinter, and SQLite Database.
"""

import sqlite3
import hashlib
import csv
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import customtkinter as ctk

# Configure CustomTkinter Appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


# ==========================================
# DATABASE MANAGER
# ==========================================
class DatabaseManager:
    def __init__(self, db_name="library.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Create Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT DEFAULT 'Librarian',
                    created_at TEXT
                )
            """)

            # Create Books table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    category TEXT NOT NULL,
                    isbn TEXT,
                    status TEXT DEFAULT 'Available',
                    added_at TEXT
                )
            """)

            # Create Transactions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id INTEGER NOT NULL,
                    borrower_name TEXT NOT NULL,
                    issue_date TEXT NOT NULL,
                    return_date TEXT,
                    status TEXT DEFAULT 'Issued',
                    FOREIGN KEY (book_id) REFERENCES books (id)
                )
            """)

            conn.commit()
            self._seed_initial_data(cursor, conn)

    def _seed_initial_data(self, cursor, conn):
        # Default Admin User
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            default_pass = self.hash_password("admin123")
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute(
                "INSERT INTO users (username, password, role, created_at) VALUES (?, ?, ?, ?)",
                ("admin", default_pass, "Admin", now)
            )

        # Sample Books
        cursor.execute("SELECT COUNT(*) FROM books")
        if cursor.fetchone()[0] == 0:
            sample_books = [
                ("The Great Gatsby", "F. Scott Fitzgerald", "Fiction", "9780743273565", "Available"),
                ("To Kill a Mockingbird", "Harper Lee", "Fiction", "9780061120084", "Available"),
                ("1984", "George Orwell", "Dystopian", "9780451524935", "Issued"),
                ("Clean Code", "Robert C. Martin", "Technology", "9780132350884", "Available"),
                ("Design Patterns", "Erich Gamma et al.", "Technology", "9780201633610", "Available"),
                ("Python Crash Course", "Eric Matthes", "Technology", "9781593279288", "Available"),
                ("Sapiens", "Yuval Noah Harari", "History", "9780062316097", "Available"),
                ("Dune", "Frank Herbert", "Sci-Fi", "9780441172719", "Issued")
            ]
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for title, author, category, isbn, status in sample_books:
                cursor.execute(
                    "INSERT INTO books (title, author, category, isbn, status, added_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (title, author, category, isbn, status, now)
                )
                if status == "Issued":
                    book_id = cursor.lastrowid
                    cursor.execute(
                        "INSERT INTO transactions (book_id, borrower_name, issue_date, status) VALUES (?, ?, ?, ?)",
                        (book_id, "Alex Johnson", datetime.now().strftime("%Y-%m-%d"), "Issued")
                    )
            conn.commit()

    # User Authentication
    def register_user(self, username, password, role="Librarian"):
        hashed = self.hash_password(password)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, password, role, created_at) VALUES (?, ?, ?, ?)",
                    (username, hashed, role, now)
                )
                conn.commit()
                return True, "User registered successfully!"
        except sqlite3.IntegrityError:
            return False, "Username already exists."

    def authenticate_user(self, username, password):
        hashed = self.hash_password(password)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, role FROM users WHERE username = ? AND password = ?", (username, hashed))
            return cursor.fetchone()

    # Book CRUD Operations
    def add_book(self, title, author, category, isbn):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO books (title, author, category, isbn, status, added_at) VALUES (?, ?, ?, ?, 'Available', ?)",
                (title, author, category, isbn, now)
            )
            conn.commit()

    def update_book(self, book_id, title, author, category, isbn):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE books SET title = ?, author = ?, category = ?, isbn = ? WHERE id = ?",
                (title, author, category, isbn, book_id)
            )
            conn.commit()

    def delete_book(self, book_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
            cursor.execute("DELETE FROM transactions WHERE book_id = ?", (book_id,))
            conn.commit()

    def get_books(self, search_query="", category="All", status="All"):
        query = """
            SELECT b.id, b.title, b.author, b.category, b.isbn, b.status, 
                   COALESCE(t.borrower_name, '-') as borrower,
                   COALESCE(t.issue_date, '-') as issue_date
            FROM books b
            LEFT JOIN transactions t ON b.id = t.book_id AND t.status = 'Issued'
            WHERE 1=1
        """
        params = []

        if search_query:
            query += " AND (b.title LIKE ? OR b.author LIKE ? OR b.isbn LIKE ?)"
            sq = f"%{search_query}%"
            params.extend([sq, sq, sq])

        if category != "All":
            query += " AND b.category = ?"
            params.append(category)

        if status != "All":
            query += " AND b.status = ?"
            params.append(status)

        query += " ORDER BY b.id DESC"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()

    def get_categories(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT category FROM books ORDER BY category")
            cats = [row[0] for row in cursor.fetchall() if row[0]]
            return ["All"] + cats

    # Issue / Return Operations
    def issue_book(self, book_id, borrower_name):
        issue_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE books SET status = 'Issued' WHERE id = ?", (book_id,))
            cursor.execute(
                "INSERT INTO transactions (book_id, borrower_name, issue_date, status) VALUES (?, ?, ?, 'Issued')",
                (book_id, borrower_name, issue_date)
            )
            conn.commit()

    def return_book(self, book_id):
        return_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE books SET status = 'Available' WHERE id = ?", (book_id,))
            cursor.execute(
                "UPDATE transactions SET status = 'Returned', return_date = ? WHERE book_id = ? AND status = 'Issued'",
                (return_date, book_id)
            )
            conn.commit()

    def get_transactions_history(self):
        query = """
            SELECT t.id, b.title, b.author, t.borrower_name, t.issue_date, COALESCE(t.return_date, 'Active'), t.status
            FROM transactions t
            JOIN books b ON t.book_id = b.id
            ORDER BY t.id DESC
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            return cursor.fetchall()

    def get_dashboard_stats(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM books")
            total_books = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM books WHERE status = 'Available'")
            available_books = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM books WHERE status = 'Issued'")
            issued_books = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]

            return {
                "total_books": total_books,
                "available_books": available_books,
                "issued_books": issued_books,
                "total_users": total_users
            }


# ==========================================
# CUSTOMTKINTER GUI APPLICATION
# ==========================================
class LibraryApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("📚 Library Management System")
        self.geometry("1180x720")
        self.minsize(980, 640)

        self.db = DatabaseManager()
        self.current_user = None

        self.setup_treeview_styles()
        self.show_login_screen()

    def setup_treeview_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # Configure Treeview styling to match CTk Dark Theme
        self.style.configure(
            "Treeview",
            background="#1E293B",
            foreground="#F8FAFC",
            fieldbackground="#1E293B",
            rowheight=32,
            font=("Segoe UI", 10)
        )
        self.style.configure(
            "Treeview.Heading",
            background="#334155",
            foreground="#F8FAFC",
            relief="flat",
            font=("Segoe UI", 10, "bold")
        )
        self.style.map(
            "Treeview",
            background=[("selected", "#0EA5E9")],
            foreground=[("selected", "#FFFFFF")]
        )

    def change_appearance_mode(self, new_mode):
        ctk.set_appearance_mode(new_mode)
        if new_mode == "Dark":
            self.style.configure("Treeview", background="#1E293B", foreground="#F8FAFC", fieldbackground="#1E293B")
            self.style.configure("Treeview.Heading", background="#334155", foreground="#F8FAFC")
        else:
            self.style.configure("Treeview", background="#FFFFFF", foreground="#0F172A", fieldbackground="#FFFFFF")
            self.style.configure("Treeview.Heading", background="#E2E8F0", foreground="#0F172A")

    # ==========================================
    # LOGIN / REGISTER SCREEN
    # ==========================================
    def show_login_screen(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        login_card = ctk.CTkFrame(self, corner_radius=15, width=420, height=480)
        login_card.grid(row=0, column=0, padx=20, pady=20)
        login_card.grid_propagate(False)

        # Title / Subtitle
        ctk.CTkLabel(login_card, text="📖 Library Portal", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(30, 5))
        ctk.CTkLabel(login_card, text="Sign in to manage library inventory", font=ctk.CTkFont(size=12), text_color="gray").pack(pady=(0, 20))

        # Tabview for Login vs Register
        auth_tabs = ctk.CTkTabview(login_card, width=360, height=320, corner_radius=10)
        auth_tabs.pack(padx=20, pady=(0, 20))

        tab_login = auth_tabs.add("🔐 Login")
        tab_reg = auth_tabs.add("👤 Register")

        # LOGIN FORM
        ctk.CTkLabel(tab_login, text="Username", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(10, 2))
        self.login_user_entry = ctk.CTkEntry(tab_login, placeholder_text="Enter username", width=310, height=38)
        self.login_user_entry.pack(pady=(0, 10))

        ctk.CTkLabel(tab_login, text="Password", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(5, 2))
        self.login_pass_entry = ctk.CTkEntry(tab_login, placeholder_text="Enter password", show="•", width=310, height=38)
        self.login_pass_entry.pack(pady=(0, 20))

        btn_login = ctk.CTkButton(tab_login, text="Sign In", font=ctk.CTkFont(size=14, weight="bold"), height=40, width=310, command=self.handle_login)
        btn_login.pack(pady=5)

        # Pre-fill admin
        self.login_user_entry.insert(0, "admin")
        self.login_pass_entry.insert(0, "admin123")

        # REGISTER FORM
        ctk.CTkLabel(tab_reg, text="New Username", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(10, 2))
        self.reg_user_entry = ctk.CTkEntry(tab_reg, placeholder_text="Choose username", width=310, height=38)
        self.reg_user_entry.pack(pady=(0, 10))

        ctk.CTkLabel(tab_reg, text="New Password", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(5, 2))
        self.reg_pass_entry = ctk.CTkEntry(tab_reg, placeholder_text="Choose password", show="•", width=310, height=38)
        self.reg_pass_entry.pack(pady=(0, 20))

        btn_reg = ctk.CTkButton(tab_reg, text="Create Account", fg_color="#10B981", hover_color="#059669", font=ctk.CTkFont(size=14, weight="bold"), height=40, width=310, command=self.handle_register)
        btn_reg.pack(pady=5)

    def handle_login(self):
        username = self.login_user_entry.get().strip()
        password = self.login_pass_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Validation Error", "Please enter both username and password.")
            return

        user = self.db.authenticate_user(username, password)
        if user:
            self.current_user = {"id": user[0], "username": user[1], "role": user[2]}
            self.show_main_dashboard()
        else:
            messagebox.showerror("Access Denied", "Invalid username or password.")

    def handle_register(self):
        username = self.reg_user_entry.get().strip()
        password = self.reg_pass_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Validation Error", "Username and password cannot be empty.")
            return

        if len(password) < 4:
            messagebox.showerror("Validation Error", "Password must be at least 4 characters long.")
            return

        success, msg = self.db.register_user(username, password)
        if success:
            messagebox.showinfo("Success", msg)
            self.reg_user_entry.delete(0, tk.END)
            self.reg_pass_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Registration Error", msg)

    # ==========================================
    # MAIN DASHBOARD SCREEN
    # ==========================================
    def show_main_dashboard(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --------------------------------------
        # LEFT SIDEBAR NAVIGATION
        # --------------------------------------
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        # Branding
        ctk.CTkLabel(self.sidebar_frame, text="📖 LibraryHub", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, padx=20, pady=(20, 10))
        ctk.CTkLabel(self.sidebar_frame, text=f"👤 {self.current_user['username']} ({self.current_user['role']})", font=ctk.CTkFont(size=12), text_color="#0EA5E9").grid(row=1, column=0, padx=20, pady=(0, 20))

        # Nav Buttons
        self.btn_nav_catalog = ctk.CTkButton(self.sidebar_frame, text="📖 Book Catalog", font=ctk.CTkFont(size=13, weight="bold"), height=38, anchor="w", command=lambda: self.select_tab("catalog"))
        self.btn_nav_catalog.grid(row=2, column=0, padx=15, pady=6, sticky="ew")

        self.btn_nav_issue = ctk.CTkButton(self.sidebar_frame, text="📤 Issue & Return", font=ctk.CTkFont(size=13, weight="bold"), fg_color="transparent", text_color=("gray10", "gray90"), height=38, anchor="w", command=lambda: self.select_tab("issue_return"))
        self.btn_nav_issue.grid(row=3, column=0, padx=15, pady=6, sticky="ew")

        self.btn_nav_add = ctk.CTkButton(self.sidebar_frame, text="➕ Manage Catalog", font=ctk.CTkFont(size=13, weight="bold"), fg_color="transparent", text_color=("gray10", "gray90"), height=38, anchor="w", command=lambda: self.select_tab("add_book"))
        self.btn_nav_add.grid(row=4, column=0, padx=15, pady=6, sticky="ew")

        self.btn_nav_history = ctk.CTkButton(self.sidebar_frame, text="📜 Audit History", font=ctk.CTkFont(size=13, weight="bold"), fg_color="transparent", text_color=("gray10", "gray90"), height=38, anchor="w", command=lambda: self.select_tab("history"))
        self.btn_nav_history.grid(row=5, column=0, padx=15, pady=6, sticky="ew")

        # Bottom Options (Theme Switcher & Logout)
        ctk.CTkLabel(self.sidebar_frame, text="Appearance Theme:", font=ctk.CTkFont(size=11), text_color="gray").grid(row=6, column=0, padx=20, pady=(10, 2), sticky="w")
        self.theme_option = ctk.CTkOptionMenu(self.sidebar_frame, values=["Dark", "Light", "System"], command=self.change_appearance_mode)
        self.theme_option.grid(row=7, column=0, padx=15, pady=(0, 15), sticky="ew")

        btn_logout = ctk.CTkButton(self.sidebar_frame, text="🚪 Logout", fg_color="#EF4444", hover_color="#DC2626", font=ctk.CTkFont(size=13, weight="bold"), height=38, command=self.show_login_screen)
        btn_logout.grid(row=8, column=0, padx=15, pady=(0, 20), sticky="ew")

        # --------------------------------------
        # RIGHT MAIN CONTENT CONTAINER
        # --------------------------------------
        self.main_content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_content.grid_rowconfigure(1, weight=1)
        self.main_content.grid_columnconfigure(0, weight=1)

        # KPI Summary Cards Header
        self.stats_container = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.stats_container.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        self.update_stats_cards()

        # Tab Frames
        self.frame_catalog = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.frame_issue_return = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.frame_add_book = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.frame_history = ctk.CTkFrame(self.main_content, fg_color="transparent")

        self.setup_catalog_tab()
        self.setup_issue_return_tab()
        self.setup_add_book_tab()
        self.setup_history_tab()

        self.select_tab("catalog")

    def update_stats_cards(self):
        for widget in self.stats_container.winfo_children():
            widget.destroy()

        stats = self.db.get_dashboard_stats()

        cards_data = [
            ("Total Books", stats["total_books"], "📚", "#0EA5E9"),
            ("Available Books", stats["available_books"], "✅", "#10B981"),
            ("Issued Books", stats["issued_books"], "📤", "#F59E0B"),
            ("Total Members", stats["total_users"], "👤", "#8B5CF6")
        ]

        for i, (title, count, icon, color) in enumerate(cards_data):
            self.stats_container.grid_columnconfigure(i, weight=1)
            card = ctk.CTkFrame(self.stats_container, corner_radius=12)
            card.grid(row=0, column=i, padx=6, sticky="ew")

            top_frame = ctk.CTkFrame(card, fg_color="transparent")
            top_frame.pack(fill="x", padx=15, pady=(12, 0))

            ctk.CTkLabel(top_frame, text=icon, font=ctk.CTkFont(size=18)).pack(side="left")
            ctk.CTkLabel(top_frame, text=title, font=ctk.CTkFont(size=12, weight="bold"), text_color="gray").pack(side="left", padx=8)

            ctk.CTkLabel(card, text=str(count), font=ctk.CTkFont(size=22, weight="bold"), text_color=color).pack(anchor="w", padx=15, pady=(2, 10))

    def select_tab(self, name):
        # Hide all frames
        self.frame_catalog.grid_forget()
        self.frame_issue_return.grid_forget()
        self.frame_add_book.grid_forget()
        self.frame_history.grid_forget()

        # Reset nav button colors
        for btn in [self.btn_nav_catalog, self.btn_nav_issue, self.btn_nav_add, self.btn_nav_history]:
            btn.configure(fg_color="transparent", text_color=("gray10", "gray90"))

        # Show selected
        if name == "catalog":
            self.frame_catalog.grid(row=1, column=0, sticky="nsew")
            self.btn_nav_catalog.configure(fg_color=["#3B82F6", "#1D4ED8"], text_color="white")
            self.refresh_catalog_table()
        elif name == "issue_return":
            self.frame_issue_return.grid(row=1, column=0, sticky="nsew")
            self.btn_nav_issue.configure(fg_color=["#3B82F6", "#1D4ED8"], text_color="white")
            self.refresh_issue_return_tab()
        elif name == "add_book":
            self.frame_add_book.grid(row=1, column=0, sticky="nsew")
            self.btn_nav_add.configure(fg_color=["#3B82F6", "#1D4ED8"], text_color="white")
        elif name == "history":
            self.frame_history.grid(row=1, column=0, sticky="nsew")
            self.btn_nav_history.configure(fg_color=["#3B82F6", "#1D4ED8"], text_color="white")
            self.refresh_history_table()

    # ------------------------------------------
    # TAB 1: BOOK CATALOG
    # ------------------------------------------
    def setup_catalog_tab(self):
        self.frame_catalog.grid_rowconfigure(1, weight=1)
        self.frame_catalog.grid_columnconfigure(0, weight=1)

        # Filter & Action Control Bar
        filter_bar = ctk.CTkFrame(self.frame_catalog, corner_radius=10)
        filter_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10), padx=2)

        ctk.CTkLabel(filter_bar, text="🔍 Search:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(15, 5), pady=10)
        self.search_entry = ctk.CTkEntry(filter_bar, placeholder_text="Title, author or ISBN...", width=220, height=35)
        self.search_entry.pack(side="left", padx=(0, 15), pady=10)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_catalog_table())

        ctk.CTkLabel(filter_bar, text="Category:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 5), pady=10)
        self.cat_filter_cb = ctk.CTkOptionMenu(filter_bar, values=self.db.get_categories(), width=140, height=35, command=lambda e: self.refresh_catalog_table())
        self.cat_filter_cb.pack(side="left", padx=(0, 15), pady=10)

        ctk.CTkLabel(filter_bar, text="Status:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 5), pady=10)
        self.status_segmented = ctk.CTkSegmentedButton(filter_bar, values=["All", "Available", "Issued"], command=lambda e: self.refresh_catalog_table())
        self.status_segmented.set("All")
        self.status_segmented.pack(side="left", padx=(0, 15), pady=10)

        # Quick Actions
        btn_delete = ctk.CTkButton(filter_bar, text="❌ Delete", fg_color="#EF4444", hover_color="#DC2626", width=80, height=35, command=self.delete_selected_book)
        btn_delete.pack(side="right", padx=(5, 15), pady=10)

        btn_edit = ctk.CTkButton(filter_bar, text="✏️ Edit", fg_color="#F59E0B", hover_color="#D97706", text_color="black", width=80, height=35, command=self.edit_selected_book)
        btn_edit.pack(side="right", padx=5, pady=10)

        # Treeview Container
        tree_container = ctk.CTkFrame(self.frame_catalog, corner_radius=10)
        tree_container.grid(row=1, column=0, sticky="nsew", padx=2)

        columns = ("id", "title", "author", "category", "isbn", "status", "borrower")
        self.catalog_tree = ttk.Treeview(tree_container, columns=columns, show="headings", selectmode="browse")

        self.catalog_tree.heading("id", text="ID", command=lambda: self.sort_treeview(self.catalog_tree, "id", False))
        self.catalog_tree.heading("title", text="Book Title", command=lambda: self.sort_treeview(self.catalog_tree, "title", False))
        self.catalog_tree.heading("author", text="Author", command=lambda: self.sort_treeview(self.catalog_tree, "author", False))
        self.catalog_tree.heading("category", text="Category", command=lambda: self.sort_treeview(self.catalog_tree, "category", False))
        self.catalog_tree.heading("isbn", text="ISBN", command=lambda: self.sort_treeview(self.catalog_tree, "isbn", False))
        self.catalog_tree.heading("status", text="Status", command=lambda: self.sort_treeview(self.catalog_tree, "status", False))
        self.catalog_tree.heading("borrower", text="Current Borrower", command=lambda: self.sort_treeview(self.catalog_tree, "borrower", False))

        self.catalog_tree.column("id", width=50, anchor="center")
        self.catalog_tree.column("title", width=240, anchor="w")
        self.catalog_tree.column("author", width=170, anchor="w")
        self.catalog_tree.column("category", width=120, anchor="center")
        self.catalog_tree.column("isbn", width=130, anchor="center")
        self.catalog_tree.column("status", width=100, anchor="center")
        self.catalog_tree.column("borrower", width=150, anchor="w")

        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.catalog_tree.yview)
        self.catalog_tree.configure(yscrollcommand=scrollbar.set)

        self.catalog_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

    def refresh_catalog_table(self):
        for item in self.catalog_tree.get_children():
            self.catalog_tree.delete(item)

        sq = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""
        cat = self.cat_filter_cb.get() if hasattr(self, "cat_filter_cb") else "All"
        st = self.status_segmented.get() if hasattr(self, "status_segmented") else "All"

        books = self.db.get_books(search_query=sq, category=cat, status=st)
        for book in books:
            # book: (id, title, author, category, isbn, status, borrower, issue_date)
            self.catalog_tree.insert("", "end", values=(book[0], book[1], book[2], book[3], book[4], book[5], book[6]))

    def sort_treeview(self, tree, col, reverse):
        l = [(tree.set(k, col), k) for k in tree.get_children('')]
        try:
            l.sort(key=lambda t: int(t[0]), reverse=reverse)
        except ValueError:
            l.sort(reverse=reverse)

        for index, (val, k) in enumerate(l):
            tree.move(k, '', index)

        tree.heading(col, command=lambda: self.sort_treeview(tree, col, not reverse))

    def edit_selected_book(self):
        selected = self.catalog_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a book to edit.")
            return

        item = self.catalog_tree.item(selected[0])
        book_id, title, author, category, isbn, status, borrower = item["values"]

        # Open Edit Dialog
        dlg = ctk.CTkToplevel(self)
        dlg.title("✏️ Edit Book")
        dlg.geometry("420x400")
        dlg.attributes("-topmost", True)

        card = ctk.CTkFrame(dlg, corner_radius=12)
        card.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(card, text="Title", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20, pady=(15, 2))
        e_title = ctk.CTkEntry(card, width=340, height=35)
        e_title.insert(0, title)
        e_title.pack(padx=20, pady=(0, 10))

        ctk.CTkLabel(card, text="Author", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20, pady=(5, 2))
        e_author = ctk.CTkEntry(card, width=340, height=35)
        e_author.insert(0, author)
        e_author.pack(padx=20, pady=(0, 10))

        ctk.CTkLabel(card, text="Category", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20, pady=(5, 2))
        e_cat = ctk.CTkEntry(card, width=340, height=35)
        e_cat.insert(0, category)
        e_cat.pack(padx=20, pady=(0, 10))

        ctk.CTkLabel(card, text="ISBN", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20, pady=(5, 2))
        e_isbn = ctk.CTkEntry(card, width=340, height=35)
        e_isbn.insert(0, isbn)
        e_isbn.pack(padx=20, pady=(0, 20))

        def save_changes():
            nt, na, nc, ni = e_title.get().strip(), e_author.get().strip(), e_cat.get().strip(), e_isbn.get().strip()
            if not nt or not na:
                messagebox.showerror("Error", "Title and Author are required.")
                return
            self.db.update_book(book_id, nt, na, nc, ni)
            messagebox.showinfo("Success", "Book updated successfully!")
            dlg.destroy()
            self.refresh_catalog_table()
            self.cat_filter_cb.configure(values=self.db.get_categories())

        ctk.CTkButton(card, text="Save Changes", font=ctk.CTkFont(size=13, weight="bold"), height=38, command=save_changes).pack(fill="x", padx=20, pady=5)

    def delete_selected_book(self):
        selected = self.catalog_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a book to delete.")
            return

        item = self.catalog_tree.item(selected[0])
        book_id, title = item["values"][0], item["values"][1]

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{title}'?"):
            self.db.delete_book(book_id)
            messagebox.showinfo("Success", "Book deleted successfully!")
            self.refresh_catalog_table()
            self.update_stats_cards()

    # ------------------------------------------
    # TAB 2: ISSUE & RETURN BOOK
    # ------------------------------------------
    def setup_issue_return_tab(self):
        self.frame_issue_return.grid_rowconfigure(0, weight=1)
        self.frame_issue_return.grid_columnconfigure(1, weight=1)

        # Left Column - Issue Book Form
        left_card = ctk.CTkFrame(self.frame_issue_return, corner_radius=12, width=360)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_card.grid_propagate(False)

        ctk.CTkLabel(left_card, text="📤 Issue a Book", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=20, pady=(20, 15))

        ctk.CTkLabel(left_card, text="Select Available Book:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20, pady=(5, 2))
        self.issue_book_cb = ctk.CTkOptionMenu(left_card, width=320, height=38)
        self.issue_book_cb.pack(padx=20, pady=(0, 15))

        ctk.CTkLabel(left_card, text="Borrower Name:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20, pady=(5, 2))
        self.borrower_entry = ctk.CTkEntry(left_card, placeholder_text="Student / Member name", width=320, height=38)
        self.borrower_entry.pack(padx=20, pady=(0, 25))

        btn_issue = ctk.CTkButton(left_card, text="Confirm Issue", fg_color="#10B981", hover_color="#059669", font=ctk.CTkFont(size=14, weight="bold"), height=42, width=320, command=self.handle_issue_book)
        btn_issue.pack(padx=20, pady=5)

        # Right Column - Currently Issued Table
        right_card = ctk.CTkFrame(self.frame_issue_return, corner_radius=12)
        right_card.grid(row=0, column=1, sticky="nsew")

        header_row = ctk.CTkFrame(right_card, fg_color="transparent")
        header_row.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(header_row, text="📋 Currently Issued Books", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
        ctk.CTkButton(header_row, text="📥 Return Selected Book", font=ctk.CTkFont(size=12, weight="bold"), height=35, command=self.handle_return_book).pack(side="right")

        cols = ("book_id", "title", "borrower", "issue_date")
        self.issued_tree = ttk.Treeview(right_card, columns=cols, show="headings", selectmode="browse")

        self.issued_tree.heading("book_id", text="ID")
        self.issued_tree.heading("title", text="Book Title")
        self.issued_tree.heading("borrower", text="Borrower")
        self.issued_tree.heading("issue_date", text="Issue Date")

        self.issued_tree.column("book_id", width=50, anchor="center")
        self.issued_tree.column("title", width=220, anchor="w")
        self.issued_tree.column("borrower", width=160, anchor="w")
        self.issued_tree.column("issue_date", width=140, anchor="center")

        scrollbar = ttk.Scrollbar(right_card, orient="vertical", command=self.issued_tree.yview)
        self.issued_tree.configure(yscrollcommand=scrollbar.set)

        self.issued_tree.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=(0, 15))
        scrollbar.pack(side="right", fill="y", padx=(0, 15), pady=(0, 15))

    def refresh_issue_return_tab(self):
        available_books = self.db.get_books(status="Available")
        self.issue_book_map = {f"{b[0]} - {b[1]} ({b[2]})": b[0] for b in available_books}

        vals = list(self.issue_book_map.keys())
        if vals:
            self.issue_book_cb.configure(values=vals)
            self.issue_book_cb.set(vals[0])
        else:
            self.issue_book_cb.configure(values=["No Available Books"])
            self.issue_book_cb.set("No Available Books")

        for item in self.issued_tree.get_children():
            self.issued_tree.delete(item)

        issued_books = self.db.get_books(status="Issued")
        for b in issued_books:
            # b: (id, title, author, category, isbn, status, borrower, issue_date)
            self.issued_tree.insert("", "end", values=(b[0], b[1], b[6], b[7]))

    def handle_issue_book(self):
        selected_book_str = self.issue_book_cb.get()
        borrower = self.borrower_entry.get().strip()

        if not selected_book_str or selected_book_str == "No Available Books":
            messagebox.showerror("Error", "No available book selected.")
            return

        if not borrower:
            messagebox.showerror("Error", "Please enter borrower name.")
            return

        book_id = self.issue_book_map[selected_book_str]
        self.db.issue_book(book_id, borrower)

        messagebox.showinfo("Success", f"Book issued successfully to {borrower}!")
        self.borrower_entry.delete(0, tk.END)
        self.refresh_issue_return_tab()
        self.update_stats_cards()

    def handle_return_book(self):
        selected = self.issued_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an issued book to return.")
            return

        item = self.issued_tree.item(selected[0])
        book_id, title = item["values"][0], item["values"][1]

        if messagebox.askyesno("Confirm Return", f"Process return for '{title}'?"):
            self.db.return_book(book_id)
            messagebox.showinfo("Success", "Book returned successfully!")
            self.refresh_issue_return_tab()
            self.update_stats_cards()

    # ------------------------------------------
    # TAB 3: ADD / MANAGE CATALOG
    # ------------------------------------------
    def setup_add_book_tab(self):
        self.frame_add_book.grid_rowconfigure(0, weight=1)
        self.frame_add_book.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(self.frame_add_book, corner_radius=15, width=460, height=480)
        card.grid(row=0, column=0, padx=20, pady=20)
        card.grid_propagate(False)

        ctk.CTkLabel(card, text="➕ Add New Book", font=ctk.CTkFont(size=20, weight="bold")).pack(anchor="w", padx=30, pady=(30, 20))

        ctk.CTkLabel(card, text="Book Title *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=30, pady=(5, 2))
        self.add_title_entry = ctk.CTkEntry(card, placeholder_text="Enter full book title", width=400, height=38)
        self.add_title_entry.pack(padx=30, pady=(0, 12))

        ctk.CTkLabel(card, text="Author Name *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=30, pady=(5, 2))
        self.add_author_entry = ctk.CTkEntry(card, placeholder_text="Enter author name", width=400, height=38)
        self.add_author_entry.pack(padx=30, pady=(0, 12))

        ctk.CTkLabel(card, text="Category", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=30, pady=(5, 2))
        self.add_cat_entry = ctk.CTkEntry(card, placeholder_text="Fiction, Tech, History...", width=400, height=38)
        self.add_cat_entry.insert(0, "General")
        self.add_cat_entry.pack(padx=30, pady=(0, 12))

        ctk.CTkLabel(card, text="ISBN Number", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=30, pady=(5, 2))
        self.add_isbn_entry = ctk.CTkEntry(card, placeholder_text="978-XXXXXXXXXX", width=400, height=38)
        self.add_isbn_entry.pack(padx=30, pady=(0, 20))

        btn_add = ctk.CTkButton(card, text="Add Book to Catalog", fg_color="#10B981", hover_color="#059669", font=ctk.CTkFont(size=14, weight="bold"), height=42, width=400, command=self.handle_add_book)
        btn_add.pack(padx=30, pady=5)

    def handle_add_book(self):
        title = self.add_title_entry.get().strip()
        author = self.add_author_entry.get().strip()
        category = self.add_cat_entry.get().strip() or "General"
        isbn = self.add_isbn_entry.get().strip() or "-"

        if not title or not author:
            messagebox.showerror("Validation Error", "Book Title and Author Name are required.")
            return

        self.db.add_book(title, author, category, isbn)
        messagebox.showinfo("Success", f"'{title}' added to library catalog!")

        self.add_title_entry.delete(0, tk.END)
        self.add_author_entry.delete(0, tk.END)
        self.add_isbn_entry.delete(0, tk.END)

        self.update_stats_cards()
        self.cat_filter_cb.configure(values=self.db.get_categories())

    # ------------------------------------------
    # TAB 4: AUDIT HISTORY & CSV EXPORT
    # ------------------------------------------
    def setup_history_tab(self):
        self.frame_history.grid_rowconfigure(1, weight=1)
        self.frame_history.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.frame_history, corner_radius=10)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10), padx=2)

        ctk.CTkLabel(header, text="📜 Borrowing & Return History", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=15, pady=12)
        btn_export = ctk.CTkButton(header, text="📊 Export to CSV", font=ctk.CTkFont(size=12, weight="bold"), height=35, command=self.export_history_csv)
        btn_export.pack(side="right", padx=15, pady=12)

        table_frame = ctk.CTkFrame(self.frame_history, corner_radius=10)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=2)

        cols = ("trans_id", "title", "author", "borrower", "issue_date", "return_date", "status")
        self.history_tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        self.history_tree.heading("trans_id", text="Tx ID")
        self.history_tree.heading("title", text="Book Title")
        self.history_tree.heading("author", text="Author")
        self.history_tree.heading("borrower", text="Borrower")
        self.history_tree.heading("issue_date", text="Issued Date")
        self.history_tree.heading("return_date", text="Returned Date")
        self.history_tree.heading("status", text="Status")

        self.history_tree.column("trans_id", width=60, anchor="center")
        self.history_tree.column("title", width=220, anchor="w")
        self.history_tree.column("author", width=160, anchor="w")
        self.history_tree.column("borrower", width=150, anchor="w")
        self.history_tree.column("issue_date", width=130, anchor="center")
        self.history_tree.column("return_date", width=130, anchor="center")
        self.history_tree.column("status", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)

        self.history_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

    def refresh_history_table(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        history = self.db.get_transactions_history()
        for row in history:
            self.history_tree.insert("", "end", values=row)

    def export_history_csv(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Export Borrowing History to CSV"
        )
        if not filepath:
            return

        try:
            history = self.db.get_transactions_history()
            with open(filepath, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Transaction ID", "Book Title", "Author", "Borrower", "Issued Date", "Returned Date", "Status"])
                writer.writerows(history)
            messagebox.showinfo("Export Successful", f"History exported successfully to:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"An error occurred while exporting: {str(e)}")


# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()
