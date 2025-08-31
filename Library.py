import tkinter as tk
from tkinter import messagebox, ttk

class LibraryManagement:
    def __init__(self, master):
        self.master = master
        self.master.title("📚 Library Management System")
        self.master.geometry("600x500")
        self.master.config(bg='#2C3E50')

        self.books = []
        self.lend_list = []
        self.librarians = []
        self.username = ""
        self.password = ""

        # Title Label
        self.title_label = tk.Label(
            self.master, text="📖 Library Management System", 
            font=("Helvetica", 20, "bold"), bg='#2C3E50', fg='white'
        )
        self.title_label.pack(pady=20)

        # Login Frame
        self.login_frame = tk.Frame(self.master, bg='#34495E', bd=5, relief="ridge")
        self.login_frame.pack(pady=20, padx=20, fill="x")

        tk.Label(self.login_frame, text="Username:", font=("Helvetica", 12), bg='#34495E', fg='white').grid(row=0, column=0, padx=10, pady=10)
        self.username_entry = tk.Entry(self.login_frame, font=("Helvetica", 12))
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(self.login_frame, text="Password:", font=("Helvetica", 12), bg='#34495E', fg='white').grid(row=1, column=0, padx=10, pady=10)
        self.password_entry = tk.Entry(self.login_frame, font=("Helvetica", 12), show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)

        self.login_button = tk.Button(self.login_frame, text="Login", command=self.login, font=("Helvetica", 12), bg="#27AE60", fg="white", relief="raised", width=12)
        self.login_button.grid(row=2, column=0, padx=10, pady=10)

        self.register_button = tk.Button(self.login_frame, text="Register", command=self.register, font=("Helvetica", 12), bg="#2980B9", fg="white", relief="raised", width=12)
        self.register_button.grid(row=2, column=1, padx=10, pady=10)

    def login(self):
        self.username = self.username_entry.get()
        self.password = self.password_entry.get()
        for librarian in self.librarians:
            if self.username == librarian[0] and self.password == librarian[1]:
                self.login_frame.destroy()
                self.title_label.config(text=f"Welcome, {self.username} 👋")
                self.library_management_screen()
                return
        messagebox.showerror("Error", "Invalid username or password")

    def register(self):
        self.username = self.username_entry.get()
        self.password = self.password_entry.get()
        for librarian in self.librarians:
            if librarian[0] == self.username:
                messagebox.showerror("Error", "Username already exists")
                return
        self.librarians.append([self.username, self.password])
        messagebox.showinfo("Success", "Registered successfully")
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)

    def library_management_screen(self):
        # Main Frame
        self.main_frame = tk.Frame(self.master, bg='#34495E', bd=5, relief="ridge")
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # Left Side - Book Operations
        left_frame = tk.Frame(self.main_frame, bg='#34495E')
        left_frame.pack(side="left", fill="y", padx=20, pady=20)

        tk.Label(left_frame, text="Book Name:", font=("Helvetica", 12), bg='#34495E', fg="white").pack(pady=5)
        self.book_entry = tk.Entry(left_frame, font=("Helvetica", 12))
        self.book_entry.pack(pady=5)

        tk.Button(left_frame, text="➕ Add Book", command=self.add_book, font=("Helvetica", 12), bg="#27AE60", fg="white", width=20).pack(pady=5)
        tk.Button(left_frame, text="❌ Remove Book", command=self.remove_book, font=("Helvetica", 12), bg="#C0392B", fg="white", width=20).pack(pady=5)
        tk.Button(left_frame, text="📤 Issue Book", command=self.issue_book, font=("Helvetica", 12), bg="#F39C12", fg="white", width=20).pack(pady=5)

        # Right Side - Book List
        right_frame = tk.Frame(self.main_frame, bg='#34495E')
        right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        tk.Label(right_frame, text="📚 Available Books", font=("Helvetica", 14, "bold"), bg='#34495E', fg="white").pack(pady=10)

        self.book_listbox = tk.Listbox(right_frame, font=("Helvetica", 12), height=15, width=40)
        self.book_listbox.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(right_frame)
        scrollbar.pack(side="right", fill="y")

        self.book_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.book_listbox.yview)

    def update_book_list(self):
        self.book_listbox.delete(0, tk.END)
        for book in self.books:
            self.book_listbox.insert(tk.END, book)

    def add_book(self):
        book = self.book_entry.get()
        if book.strip() == "":
            messagebox.showerror("Error", "Book name cannot be empty")
            return
        if book in self.books:
            messagebox.showerror("Error", "Book already exists")
            return
        self.books.append(book)
        messagebox.showinfo("Success", "Book added successfully")
        self.book_entry.delete(0, tk.END)
        self.update_book_list()

    def remove_book(self):
        book = self.book_entry.get()
        if book in self.books:
            self.books.remove(book)
            messagebox.showinfo("Success", "Book removed successfully")
        else:
            messagebox.showerror("Error", "Book not found")
        self.book_entry.delete(0, tk.END)
        self.update_book_list()

    def issue_book(self):
        book = self.book_entry.get()
        if book in self.books:
            self.lend_list.append(book)
            self.books.remove(book)
            messagebox.showinfo("Success", f"'{book}' issued successfully")
        else:
            messagebox.showerror("Error", "Book not found")
        self.book_entry.delete(0, tk.END)
        self.update_book_list()


if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryManagement(root)
    root.mainloop()
