import tkinter as tk
from tkinter import messagebox, ttk
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF
import webbrowser
import os
import xml.etree.ElementTree as ET
# add if any

# Load RDF graph
#g = Graph()
#g.parse("TSW_book_recommender_system_books_v4.owl")
#EX = Namespace("http://example.org/book.owl#")
#g.bind("ex", EX)

# --- Load Ontology and RDF Graph ---
g = Graph()
g.parse("TSW_book_recommender_system_books_v4.owl")

EX = Namespace("http://example.org/book.owl#")  
g.bind("ex", EX)

# --- User Data (Stored in XML) ---
USER_XML = "users.xml"

def load_users_from_xml():
    users = {}
    if not os.path.exists(USER_XML):
        return users
    tree = ET.parse(USER_XML)
    root = tree.getroot()
    for user in root.findall("user"):
        email = user.find("email").text.strip().lower()
        password = user.find("password").text
        users[email] = password
    return users

def save_user_to_xml(email, password):
    if not os.path.exists(USER_XML):
        root = ET.Element("users")
        tree = ET.ElementTree(root)
    else:
        tree = ET.parse(USER_XML)
        root = tree.getroot()

    user_elem = ET.Element("user")
    email_elem = ET.SubElement(user_elem, "email")
    email_elem.text = email
    pw_elem = ET.SubElement(user_elem, "password")
    pw_elem.text = password
    root.append(user_elem)

    tree.write(USER_XML)

# --- Login & Register Page ---
class LoginRegister:
    def __init__(self, root):
        self.root = root
        self.root.title("SemantiRead - Login/Register")
        self.root.geometry("500x380")

        self.frame = tk.Frame(self.root)
        self.frame.pack(padx=20, pady=20)
        tk.Label(self.frame, text="Welcome to SemantiRead", font=("Calibri", 20)).grid(row=0, columnspan=2, pady=10)

        tk.Label(self.frame, text="Email", font=("Calibri", 14)).grid(row=1, column=0, sticky="e", padx=10, pady=5)
        self.email_entry = tk.Entry(self.frame, font=("Calibri", 14))
        self.email_entry.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(self.frame, text="Password", font=("Calibri", 14)).grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self.pass_entry = tk.Entry(self.frame, show="*", font=("Calibri", 14))
        self.pass_entry.grid(row=2, column=1, padx=10, pady=5)

        tk.Label(self.frame, text="Confirm Password", font=("Calibri", 14)).grid(row=3, column=0, sticky="e", padx=10, pady=5)
        self.confirm_entry = tk.Entry(self.frame, show="*", font=("Calibri", 14))
        self.confirm_entry.grid(row=3, column=1, padx=10, pady=5)

        self.show_pw_var = tk.BooleanVar()
        tk.Checkbutton(self.frame, text="Show Password", variable=self.show_pw_var, command=self.toggle_password).grid(row=4, column=1, sticky="w", pady=5, padx=10)

        button_frame = tk.Frame(self.frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=10)
        tk.Button(button_frame, text="Register", font=("Calibri", 12), bg="lightblue", width=10,
                  command=self.register).pack(side="left", padx=10)
        tk.Button(button_frame, text="Login", font=("Calibri", 12), bg="lightgreen", width=10,
                  command=self.login).pack(side="left", padx=10)
        
        tk.Button(self.frame, text="Forget Password", font=("Calibri", 12), bg="mistyrose", width=25,
                  command=self.prompt_email_for_reset).grid(row=6, column=0, columnspan=2, pady=10)

    def register(self):
        users = load_users_from_xml()
        email = self.email_entry.get().strip().lower()
        pw = self.pass_entry.get()
        cpw = self.confirm_entry.get()

        if not email or not pw or not cpw:
            messagebox.showerror("Error", "Please fill in all fields")
        elif pw != cpw:
            messagebox.showerror("Error", "Passwords do not match")
        elif len(pw) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters long")
        elif email in users:
            messagebox.showerror("Error", "Email already registered")
        elif "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showerror("Error", "Please enter a valid email address. e.g. example@domain.com")
        else:
            save_user_to_xml(email, pw)
            messagebox.showinfo("Success", "Registered successfully!")
            self.email_entry.delete(0, tk.END)
            self.pass_entry.delete(0, tk.END)
            self.confirm_entry.delete(0, tk.END)

    def login(self):
        users = load_users_from_xml()
        email = self.email_entry.get().strip().lower()
        pw = self.pass_entry.get()
        cpw = self.confirm_entry.get()

        if not email or not pw or not cpw:
            messagebox.showerror("Error", "Please fill in all fields")
        elif "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showerror("Error", "Please enter a valid email address. e.g. example@domain.com")
        elif email not in users:
            messagebox.showerror("Error", "Email not registered")
        elif pw != cpw:
            messagebox.showerror("Error", "Passwords do not match")
        elif users[email] != pw:
            messagebox.showerror("Error", "Incorrect password")
        else:
            self.current_user = email
            name = email.split("@")[0].capitalize()

            messagebox.showinfo("Success", f"Welcome, {name}!")
            self.frame.destroy()
            MainPage(self.root, name)

    def toggle_password(self):
        show = "" if self.show_pw_var.get() else "*"
        self.pass_entry.config(show=show)
        self.confirm_entry.config(show=show)

    def prompt_email_for_reset(self):
        email = self.email_entry.get().strip().lower()
        if not email:
            messagebox.showerror("Error", "Please enter your email first")
            return

        users = load_users_from_xml()
        if email not in users:
            messagebox.showerror("Error", "Email not registered")
            return

        ChangePasswordWindow(self.root, email)
    
class ChangePasswordWindow:
    def __init__(self, parent, email):
        self.email = email
        self.top = tk.Toplevel(parent)
        self.top.title("SemantiRead - Change Password")
        self.top.geometry("500x300")

        tk.Label(self.top, text="Change Your Password", font=("Calibri", 20)).pack(pady=15)

        self.frame = tk.Frame(self.top)
        self.frame.pack(pady=10)

        tk.Label(self.frame, text="New Password:", font=("Calibri", 14)).grid(row=0, column=0, pady=5, sticky="e")
        self.new_entry = tk.Entry(self.frame, show="*", font=("Calibri", 14), width=25)
        self.new_entry.grid(row=0, column=1)

        tk.Label(self.frame, text="Confirm New Password:", font=("Calibri", 14)).grid(row=1, column=0, pady=5, sticky="e")
        self.confirm_entry = tk.Entry(self.frame, show="*", font=("Calibri", 14), width=25)
        self.confirm_entry.grid(row=1, column=1)

        self.show_pw_var = tk.BooleanVar()
        tk.Checkbutton(self.frame, text="Show Password", variable=self.show_pw_var,
                       command=self.toggle_password).grid(row=2, column=1, sticky="w", pady=5)

        tk.Button(self.top, text="Reset Password", command=self.update_password,
                  bg="mistyrose", fg="black", font=("Calibri", 12)).pack(pady=20)

    def toggle_password(self):
        show = "" if self.show_pw_var.get() else "*"
        self.new_entry.config(show=show)
        self.confirm_entry.config(show=show)

    def update_password(self):
        new = self.new_entry.get()
        confirm = self.confirm_entry.get()

        if not new or not confirm:
            messagebox.showerror("Error", "Please fill in all fields")
        elif new != confirm:
            messagebox.showerror("Error", "Passwords do not match")
        elif len(new) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters")
        else:
            self._save_new_password(self.email, new)
            messagebox.showinfo("Success", "Password updated successfully!")
            self.top.destroy()

    def _save_new_password(self, email, new_password):
        tree = ET.parse(USER_XML)
        root = tree.getroot()
        for user in root.findall("user"):
            if user.find("email").text.strip().lower() == email:
                user.find("password").text = new_password
                break
        tree.write(USER_XML)

# --- Main Page After Login ---
class MainPage:
    def __init__(self, root, user_name):
        self.root = root
        self.current_user = user_name
        self.root.title("📚 SemantiRead – Main Menu")
        self.root.geometry("850x545")
        self.root.configure(bg="#f0f4f7")

        tk.Label(root, text=f"Hello, {user_name}!", font=("Helvetica", 20, "bold"), bg="#f0f4f7").pack(pady=10)
        tk.Label(root, text="Welcome to SemantiRead", font=("Helvetica", 20, "bold"), bg="#f0f4f7").pack(pady=10, padx=20)

        tk.Button(root, text="📚 Book Library", font=("Arial", 14), width=25, bg="#4a90e2", fg="white",
                command=self.open_book_library).pack(pady=10)

        tk.Button(root, text="🤖 Book Recommendations", font=("Arial", 14), width=25, bg="#4caf50", fg="white",
                command=self.open_bookrecommendations).pack(pady=10)

        tk.Button(root, text="🔍 Filter & Search", font=("Arial", 14), width=25, bg="#f39c12", fg="white",
                command=self.open_filter_search).pack(pady=10)

        tk.Button(root, text="🚪 Logout", font=("Arial", 14), width=25, bg="#e74c3c", fg="white",
                command=self.logout).pack(pady=30)

    def open_book_library(self):
        self.root.destroy()
        root = tk.Tk()
        BookApp(root, self.current_user)
        root.mainloop()

    def open_bookrecommendations(self):
        self.root.destroy()
        root = tk.Tk()
        BookRecommendations(root, self.current_user)
        root.mainloop()

    def open_filter_search(self):
        self.root.destroy()
        root = tk.Tk()
        # FilterSearch(root)
        root.mainloop()

    def logout(self):
        result = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if result == True:
            self.root.destroy()
        elif result == False:
            return
        root = tk.Tk()
        LoginRegister(root)
        root.mainloop()


# --- Book Library Page ---
class BookApp:
    def __init__(self, root, user_name):
        self.root = root
        self.user_name = user_name
        self.root.title("📚 SemantiRead – Book Library")
        self.root.geometry("850x500")
        self.root.configure(bg="#f0f4f7")

        self.book_data_list = []

        # Title
        tk.Label(root, text="Welcome to SemantiRead", font=("Helvetica", 18, "bold"), bg="#f0f4f7").pack(pady=10)

        # Treeview with scrollbar
        tree_frame = tk.Frame(root, bg="#f0f4f7")
        tree_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        self.tree = ttk.Treeview(tree_frame, columns=("No", "Title", "Author", "Genre", "Published"), show="headings", yscrollcommand=scrollbar.set)
        self.tree.heading("No", text="🔢 No.")
        self.tree.heading("Title", text="📘 Title")
        self.tree.heading("Author", text="✍️ Author")
        self.tree.heading("Genre", text="📂 Genre")
        self.tree.heading("Published", text="📅 Published")

        self.tree.column("No", width=50, anchor="center")
        self.tree.column("Title", anchor="w")
        self.tree.column("Author", anchor="w")
        self.tree.column("Genre", anchor="w")
        self.tree.column("Published", width=100, anchor="center")

        self.tree.pack(side="left", fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree.yview)

        tk.Button(root, text="🔍 View Book Details", command=self.view_book, bg="#4a90e2", fg="white",
                font=("Arial", 12), relief="raised").pack(pady=5)
        
        tk.Button(self.root, text="🔙 Back to Main Menu", command=lambda: [self.root.destroy(), self.back_to_main()],
                bg="gray", fg="white", font=("Arial", 12)).pack(pady=5)

        self.load_books()

    def back_to_main(self):
        root = tk.Tk()
        MainPage(root, self.user_name)
        root.mainloop()

    def load_books(self):
        query = """
        PREFIX ex: <http://example.org/book.owl#>
        SELECT ?isbn ?title ?author ?category ?genre ?published ?description ?language ?age_group ?reading_level ?format ?pages ?url ?price WHERE {
            ?book a ex:Book ;
                ex:ISBN ?isbn ;
                ex:BookTitle ?title ;
                ex:Author ?author ;
                ex:hasCategory ?category ;
                ex:hasGenre ?genre ;
                ex:Years_of_publication ?published ;
                ex:Short_description ?description ;
                ex:hasLanguage ?language ;
                ex:hasAgeGroup ?age_group ;
                ex:hasReadingLevel ?reading_level ;
                ex:Format ?format ;
                ex:Number_of_pages ?pages ;
                ex:ProductURL ?url ;
                ex:price_MYR ?price .
        }
        """
        results = g.query(query)
        for i, row in enumerate(results, 1):
            book_data = [str(val).split("#")[-1] if isinstance(val, URIRef) else str(val) for val in row]
            self.book_data_list.append(book_data)
            self.tree.insert("", "end", values=(i, book_data[1], book_data[2], book_data[4], book_data[5]))

    def view_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a book to view details.")
            return
        index = self.tree.index(selected[0])
        book_data = self.book_data_list[index]
        self.show_book_details(book_data)
        
    def show_book_details(self, book_data):
        details_win = tk.Toplevel(self.root)
        details_win.title("📖 Book Details")
        details_win.configure(bg="#ffffff")

        tk.Label(details_win, text="📖 Book Details", font=("Helvetica", 16, "bold"), bg="#ffffff").pack(pady=10)
        tk.Label(details_win, text="Here are the details of the selected book:", font=("Arial", 12), bg="#ffffff").pack(pady=5)

        details_frame = tk.Frame(details_win, bg="#ffffff")
        details_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        labels = ["ISBN", "Title", "Author", "Category", "Genre", "Years of Publication",
                  "Short Description", "Language", "Age Group", "Reading Level",
                  "Format", "Number of Pages", "Product URL", "Price (MYR)"]

        if len(book_data) != 14:
            messagebox.showerror("Error", "Book data is incomplete.")
            return

        for i, label_text in enumerate(labels):
            tk.Label(details_frame, text=label_text + ":", font=("Arial", 12, "bold"), bg="#ffffff").grid(row=i, column=0, padx=10, pady=5, sticky="e")
            value = book_data[i]
            if i == 6 or i == 1:
                val_label = tk.Label(details_frame, text=value, font=("Arial", 12), bg="#ffffff", wraplength=600, justify="left")
            elif i == 12:
                val_label = tk.Label(details_frame, text=value, font=("Arial", 12, "underline"), fg="blue", bg="#ffffff", cursor="hand2")
                val_label.bind("<Button-1>", lambda e, url=value: webbrowser.open_new(url))
            else:
                val_label = tk.Label(details_frame, text=value, font=("Arial", 12), bg="#ffffff")
            val_label.grid(row=i, column=1, padx=10, pady=5, sticky="w")

        tk.Button(details_win, text="🔙 Back", command=details_win.destroy, bg="#4a90e2", fg="white",
                  font=("Arial", 12), relief="raised").pack(pady=20)

# --- Book Recommendations Page ---
class BookRecommendations:
    def __init__(self, root, user_name):
        self.root = root
        self.user_name = user_name
        self.root.title("📚 SemantiRead – Recommendations")
        self.root.geometry("700x400")
        self.root.configure(bg="#f0f4f7")

        self.answers = {}
        self.steps = [
            self.welcome_page,
            self.genre_page,
            self.age_group_page,
            self.reading_level_page,
            self.language_page,
            self.price_page,
            self.result_page
        ]
        self.current_step = 0
        self.main_frame = tk.Frame(self.root, bg="#f0f4f7")
        self.main_frame.pack(expand=True, fill="both")
        self.steps[self.current_step]()

    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def next_step(self):
        self.current_step += 1
        self.clear_frame()
        self.steps[self.current_step]()

    def back_to_main(self):
        self.root.destroy()
        root = tk.Tk()
        MainPage(root, self.user_name)  # Replace with your actual MainPage class
        root.mainloop()

    def get_distinct_values(self, property_uri):
        query = f"""
        PREFIX ex: <http://example.org/book.owl#>
        SELECT DISTINCT ?val WHERE {{
            ?book ex:{property_uri} ?val .
        }}
        """
        return sorted({str(row[0]).split("#")[-1] for row in g.query(query)})

    def create_input_page(self, question, key, property_name):
        tk.Label(self.main_frame, text=question, font=("Helvetica", 18), bg="#f0f4f7").pack(pady=20)

        value_list = self.get_distinct_values(f"has{property_name}")
        combo = ttk.Combobox(self.main_frame, values=value_list, font=("Arial", 12), state="readonly")  # 👈 Disable typing
        combo.pack(pady=10)

        def save_answer():
            val = combo.get().strip()
            if val:
                self.answers[key] = val
            self.next_step()

        def skip_question():
            self.next_step()

        button_frame = tk.Frame(self.main_frame, bg="#f0f4f7")
        button_frame.pack(pady=20)

        tk.Button(button_frame, text="Next", font=("Arial", 12), bg="#4caf50", fg="white",
                command=save_answer).pack(side="left", padx=10)
        tk.Button(button_frame, text="Skip", font=("Arial", 12), bg="gray", fg="white",
                command=skip_question).pack(side="left", padx=10)


    def welcome_page(self):
        tk.Label(self.main_frame, text="Hi there! Ready to find your perfect book match?\nLet’s get started with a few quick questions.",
                 font=("Helvetica", 16), bg="#f0f4f7", wraplength=500, justify="center").pack(pady=60)
        tk.Button(self.main_frame, text="Start", font=("Arial", 12), bg="#4a90e2", fg="white",
                  command=self.next_step).pack(pady=20)
        tk.Button(self.main_frame, text="Back to Main Menu", command=self.back_to_main,
                  font=("Arial", 10), bg="gray", fg="white").pack(pady=10)

    def genre_page(self):
        self.create_input_page("What genre do you enjoy most?", "genre", "Genre")

    def age_group_page(self):
        self.create_input_page("Which age group best describes you?", "age_group", "AgeGroup")

    def reading_level_page(self):
        self.create_input_page("How would you describe your reading level?", "reading_level", "ReadingLevel")

    def language_page(self):
        self.create_input_page("What language do you prefer to read in?", "language", "Language")

    def price_page(self):
        self.create_input_page("What’s your ideal price range?", "price", "PriceCategory")

    def result_page(self):
        genre = self.answers.get("genre", "")
        age = self.answers.get("age_group", "")
        level = self.answers.get("reading_level", "")
        lang = self.answers.get("language", "")
        price = self.answers.get("price", "")

        tk.Label(self.main_frame, text="📚 Your Recommendations", font=("Helvetica", 18, "bold"), bg="#f0f4f7").pack(pady=10)

        result_frame = tk.Frame(self.main_frame, bg="#f0f4f7")
        result_frame.pack(pady=10, fill="both", expand=True)

        scrollbar = ttk.Scrollbar(result_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        tree = ttk.Treeview(result_frame, columns=("Title", "Author", "Genre"), show="headings", yscrollcommand=scrollbar.set)
        tree.heading("Title", text="📘 Title")
        tree.heading("Author", text="✍️ Author")
        tree.heading("Genre", text="📂 Genre")
        tree.column("Title", anchor="w")
        tree.column("Author", anchor="w")
        tree.column("Genre", anchor="w")
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=tree.yview)

        self.recommended_books = []

        # Mapping user answers to ontology-safe names
       

        def sanitize_uri_value(val):
            safe_val = val.replace('"', '\\"')
            return f"<http://example.org/book.owl#{safe_val}>"


        #  Build FILTER section using URI references, not string literals
        filter_lines = []

        if genre:
            filter_lines.append(f"?book ex:hasGenre {sanitize_uri_value(genre)} .")

        if lang:
            filter_lines.append(f"?book ex:hasLanguage ex:{lang} .")
        if age:
            filter_lines.append(f"?book ex:hasAgeGroup ex:{age} .")
        if level:
            filter_lines.append(f"?book ex:hasReadingLevel ex:{level} .")
        if price:
            filter_lines.append(f"?book ex:hasPriceCategory ex:{price} .")

        filters_block = "\n            ".join(filter_lines)

        query = f"""
        PREFIX ex: <http://example.org/book.owl#>
        SELECT ?isbn ?title ?author ?category ?genre ?published ?description ?language ?age_group ?reading_level ?format ?pages ?url ?price WHERE {{
            ?book a ex:Book ;
                ex:ISBN ?isbn ;
                ex:BookTitle ?title ;
                ex:Author ?author ;
                ex:hasCategory ?category ;
                ex:hasGenre ?genre ;
                ex:Years_of_publication ?published ;
                ex:Short_description ?description ;
                ex:hasLanguage ?language ;
                ex:hasAgeGroup ?age_group ;
                ex:hasReadingLevel ?reading_level ;
                ex:Format ?format ;
                ex:Number_of_pages ?pages ;
                ex:ProductURL ?url ;
                ex:price_MYR ?price .
            {filters_block}
        }}
        """

        results = g.query(query)
        for row in results:
            book_data = [str(val).split("#")[-1] if isinstance(val, URIRef) else str(val) for val in row]
            self.recommended_books.append(book_data)
            tree.insert("", "end", values=(book_data[1], book_data[2], book_data[4]))

        def view_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select a book to view details.")
                return
            index = tree.index(selected[0])
            book = self.recommended_books[index]
            self.show_book_details(book)

        tk.Button(self.main_frame, text="🔍 View Book Details", font=("Arial", 12), bg="#4a90e2", fg="white",
                command=view_selected).pack(pady=10)

        tk.Button(self.main_frame, text="Back to Main Menu", command=self.back_to_main,
                font=("Arial", 12), bg="gray", fg="white").pack(pady=5)


    def show_book_details(self, book_data):
        details_win = tk.Toplevel(self.root)
        details_win.title("📖 Book Details")
        details_win.configure(bg="#ffffff")

        tk.Label(details_win, text="📖 Book Details", font=("Helvetica", 16, "bold"), bg="#ffffff").pack(pady=10)
        tk.Label(details_win, text="Here are the details of the selected book:", font=("Arial", 12), bg="#ffffff").pack(pady=5)

        details_frame = tk.Frame(details_win, bg="#ffffff")
        details_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        labels = ["ISBN", "Title", "Author", "Category", "Genre", "Years of Publication",
                "Short Description", "Language", "Age Group", "Reading Level",
                "Format", "Number of Pages", "Product URL", "Price (MYR)"]

        if len(book_data) != 14:
            messagebox.showerror("Error", "Book data is incomplete.")
            return

        for i, label_text in enumerate(labels):
            tk.Label(details_frame, text=label_text + ":", font=("Arial", 12, "bold"), bg="#ffffff").grid(row=i, column=0, padx=10, pady=5, sticky="e")
            value = book_data[i]
            if i == 6 or i == 1:
                val_label = tk.Label(details_frame, text=value, font=("Arial", 12), bg="#ffffff", wraplength=600, justify="left")
            elif i == 12:
                val_label = tk.Label(details_frame, text=value, font=("Arial", 12, "underline"), fg="blue", bg="#ffffff", cursor="hand2")
                val_label.bind("<Button-1>", lambda e, url=value: webbrowser.open_new(url))
            else:
                val_label = tk.Label(details_frame, text=value, font=("Arial", 12), bg="#ffffff")
            val_label.grid(row=i, column=1, padx=10, pady=5, sticky="w")

        tk.Button(details_win, text="🔙 Back", command=details_win.destroy, bg="#4a90e2", fg="white",
                font=("Arial", 12), relief="raised").pack(pady=20)




        



# --- Filter & Search Page ---
# class FilterSearch:

# --- Start the Application ---
if __name__ == "__main__":
    root = tk.Tk()
    app = LoginRegister(root)
    root.mainloop()
