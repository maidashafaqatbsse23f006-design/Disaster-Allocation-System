import tkinter as tk
from tkinter import ttk, messagebox
from services.volunteer_service import VolunteerService
from styles import Styles

class VolunteerView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Styles.BACKGROUND_COLOR)
        self.parent = parent
        self.service = VolunteerService()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        header_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        header_frame.pack(fill="x", pady=10)
        
        tk.Label(header_frame, text="Volunteer Management", font=Styles.TITLE_FONT, bg=Styles.BACKGROUND_COLOR, fg=Styles.PRIMARY_COLOR).pack(side="left")
        
        add_btn = tk.Button(header_frame, text="+ Register Volunteer", command=self.open_add_dialog, **Styles.BUTTON_STYLE)
        add_btn.pack(side="right")

        columns = ("ID", "Name", "Contact", "Skills", "Availability", "Team")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        
        # Configure column widths and alignment
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Name", width=180)
        self.tree.column("Contact", width=130)
        self.tree.column("Skills", width=150)
        self.tree.column("Availability", width=120, anchor="center")
        self.tree.column("Team", width=120)
        
        for col in columns:
            self.tree.heading(col, text=col)
        
        # Apply improved styling
        Styles.configure_treeview(self.tree)
            
        self.tree.pack(fill="both", expand=True, pady=10)
        
        scrollbar = ttk.Scrollbar(self.tree, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        
    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        rows = self.service.get_all_volunteers()
        
        # Insert rows with alternating colors
        for idx, row in enumerate(rows):
            display_row = list(row)
            if display_row[5] is None:
                display_row[5] = "Unassigned"
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=tuple(display_row), tags=(tag,))

    def open_add_dialog(self):
        AddVolunteerDialog(self.parent, self.service, self.load_data)

class AddVolunteerDialog(tk.Toplevel):
    def __init__(self, parent, service, on_close_callback):
        super().__init__()
        self.service = service
        self.on_close_callback = on_close_callback
        self.title("Register Volunteer")
        self.geometry("400x500")
        self.configure(bg=Styles.BACKGROUND_COLOR)
        self.setup_form()

    def setup_form(self):
        frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Full Name", **Styles.LABEL_STYLE).pack(anchor="w")
        self.name_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.name_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Contact Number", **Styles.LABEL_STYLE).pack(anchor="w")
        self.contact_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.contact_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Skills", **Styles.LABEL_STYLE).pack(anchor="w")
        self.skills_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.skills_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Availability", **Styles.LABEL_STYLE).pack(anchor="w")
        self.avail_combo = ttk.Combobox(frame, values=["Available", "Assigned", "Unavailable"])
        self.avail_combo.pack(fill="x", pady=5)
        self.avail_combo.current(0)
        
        submit_btn = tk.Button(frame, text="Register", command=self.save_volunteer, **Styles.BUTTON_STYLE)
        submit_btn.pack(pady=20, fill="x")

    def save_volunteer(self):
        name = self.name_entry.get()
        contact = self.contact_entry.get()
        skills = self.skills_entry.get()
        avail = self.avail_combo.get()

        if not (name and contact):
            messagebox.showwarning("Validation", "Name and Contact are required.")
            return

        if self.service.add_volunteer(name, contact, skills, avail):
            messagebox.showinfo("Success", "Volunteer registered successfully.")
            self.on_close_callback()
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to register volunteer.")
