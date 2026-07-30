# 📚 Modern Library Management System (CustomTkinter GUI)

A modern, high-performance **Library Management System** built with **Python 3**, **CustomTkinter**, and **SQLite3 Database**.  
Featuring a sleek dark/light mode desktop UI with rounded widgets, sidebar navigation, real-time analytics, book issue/return tracking, and audit reporting.

---

## ✨ Key Features

- 🎨 **Sleek CustomTkinter UI**: Native desktop interface with rounded corners, dark/light theme switching, and smooth animations.
- 📌 **Left Sidebar Navigation**: Quick access to **Book Catalog**, **Issue & Return**, **Manage Catalog**, and **Audit History**.
- 💾 **SQLite Database Engine**: Data automatically persists in `library.db` (`users`, `books`, and `transactions` tables).
- 🔐 **Librarian Authentication**: Password hashing using SHA-256 for secure logins and account creation.
- 📊 **Real-time Analytics Cards**: Live stats for **Total Books**, **Available Books**, **Issued Books**, and **Total Members**.
- 🔍 **Advanced Search & Filtering**: Real-time title/author/ISBN search, category dropdown, and status segmented controls.
- 📤 **Issue & Return Workflow**: 1-click book issuing to borrowers and return processing.
- 📜 **Audit History & CSV Export**: Export borrowing transaction logs to CSV files with 1-click.

---

## 🛠️ Default Admin Credentials

On first run, sample books and a default administrator account are automatically created:

- **Username**: `admin`
- **Password**: `admin123`

---

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/Library-Management-System.git
   cd Library-Management-System
   ```

2. **Install requirements**:
   ```bash
   pip install customtkinter
   ```

3. **Run the Application**:
   ```bash
   python Library.py
   ```

---

## 📊 Database Schema

`library.db` automatically manages three relational tables:

- `users` — `id`, `username`, `password` (SHA-256), `role`, `created_at`
- `books` — `id`, `title`, `author`, `category`, `isbn`, `status`, `added_at`
- `transactions` — `id`, `book_id`, `borrower_name`, `issue_date`, `return_date`, `status`

---

## 📄 License

This project is open source under the [MIT License](LICENSE).