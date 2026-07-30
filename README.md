<div align="center">

# 📚 Modern Library Management System

[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![GUI Framework](https://img.shields.io/badge/GUI-CustomTkinter-0EA5E9.svg)](https://github.com/TomSchimansky/CustomTkinter)
[![Database Engine](https://img.shields.io/badge/Database-SQLite3-10B981.svg?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Open Source](https://img.shields.io/badge/Open%20Source-%E2%9D%A4-red.svg)](https://github.com/swarajchikhale/Library-Management-System)

A modern, high-performance desktop application for managing library operations, built with **Python 3**, **CustomTkinter**, and **SQLite3**. Features a sleek dark/light mode UI, real-time inventory analytics, automated database persistence, and audit logging.

</div>

---

## 🌟 Highlights & Features

- 🎨 **Modern CustomTkinter UI**: Native desktop interface with rounded corners, responsive dark/light mode toggling, and smooth transitions.
- 📌 **Sidebar Navigation Bar**: Quick tab switching between **Book Catalog**, **Issue & Return**, **Manage Catalog**, and **Audit History**.
- 📊 **Real-time Analytics Dashboard**: Dynamic KPI summary cards tracking Total Books, Available Inventory, Issued Books, and Registered Members.
- 💾 **Automated SQLite Persistence**: Zero configuration required; data automatically persists across application launches in `library.db`.
- 🔐 **Secure Authentication**: SHA-256 password hashing for librarian accounts with built-in login and registration flows.
- 🔍 **Real-Time Multi-Criteria Search**: Search catalog entries by Title, Author, or ISBN with live category and availability status filters.
- 📤 **1-Click Issue & Return**: Simplified borrowing workflow for assigning books to members and processing returns.
- 📜 **Audit History & CSV Export**: Comprehensive transaction logs with 1-click CSV export functionality for reporting.
- ⚡ **Zero Complex Dependencies**: Requires only `customtkinter` on top of Python standard libraries (`sqlite3`, `hashlib`, `csv`, `tkinter`).

---

## 🔑 Default Administrator Credentials

Upon first execution, the system automatically initializes `library.db` with sample catalog items and a default librarian account:

| Credential | Value |
| :--- | :--- |
| **Username** | `admin` |
| **Password** | `admin123` |
| **Role** | `Admin` |

> [!TIP]
> You can create additional librarian accounts anytime using the **Register** tab on the login screen.

---

## 📦 Installation & Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/swarajchikhale/Library-Management-System.git
cd Library-Management-System
```

### 2. Install Required Dependencies
```bash
pip install customtkinter
```

### 3. Launch the Application
```bash
python Library.py
```

---

## 🖥️ User Interface Overview

```
 ____________________________________________________________________________________
| 📖 LibraryHub | 📚 Total: 8  |  ✅ Available: 6  |  📤 Issued: 2  |  👤 Members: 1 |
|_______________|____________________________________________________________________|
|               |  🔍 Search: [ Title / Author / ISBN ] [ Category: All ▾ ] [ Status ] |
|  📖 Catalog   | ------------------------------------------------------------------ |
|  📤 Issue     |  ID  | Book Title          | Author          | Category | Status   |
|  ➕ Add Book  |  1   | Clean Code          | Robert C. Martin| Tech     | Available|
|  📜 History   |  2   | Dune                | Frank Herbert   | Sci-Fi   | Issued   |
|               |  3   | The Great Gatsby    | F. Fitzgerald   | Fiction  | Available|
|  Theme: Dark ▾| ------------------------------------------------------------------ |
|  🚪 Logout    | [ ✏️ Edit Selected ]                        [ ❌ Delete Selected ] |
|_______________|____________________________________________________________________|
```

---

## 🗄️ Database Architecture

The SQLite database (`library.db`) manages three relational tables with automated integrity checks:

```mermaid
erDiagram
    USERS {
        int id PK
        string username UK
        string password
        string role
        string created_at
    }
    BOOKS {
        int id PK
        string title
        string author
        string category
        string isbn
        string status
        string added_at
    }
    TRANSACTIONS {
        int id PK
        int book_id FK
        string borrower_name
        string issue_date
        string return_date
        string status
    }
    BOOKS ||--o{ TRANSACTIONS : "tracks"
```

---

## 📂 Project Structure

```
Library-Management-System/
│
├── Library.py           # Main application code (GUI + Database Engine)
├── README.md            # Project documentation
├── library.db           # SQLite database (auto-generated on first run)
└── .gitignore           # Git ignore rules
```

---

## 🤝 Contributing

Contributions are welcome! If you'd like to improve the UI, add new features, or optimize database queries:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/AmazingFeature`)
3. **Commit** your changes (`git commit -m 'Add AmazingFeature'`)
4. **Push** to the branch (`git checkout push origin feature/AmazingFeature`)
5. **Open** a Pull Request

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more details.