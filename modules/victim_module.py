import tkinter as tk
from tkinter import ttk, messagebox
from services.victim_service import VictimService
from services.shelter_service import ShelterService
from styles import Styles

class VictimView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Styles.BACKGROUND_COLOR)
        self.parent = parent
        self.service = VictimService()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        header_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        header_frame.pack(fill="x", pady=10)
        
        tk.Label(header_frame, text="Victim Registration", font=Styles.TITLE_FONT, bg=Styles.BACKGROUND_COLOR, fg=Styles.PRIMARY_COLOR).pack(side="left")
        
        add_btn = tk.Button(header_frame, text="+ Register Victim", command=self.open_add_dialog, **Styles.BUTTON_STYLE)
        add_btn.pack(side="right")

        columns = ("ID", "Name", "Age", "Gender", "Address", "Shelter", "Status")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        
        # Configure column widths and alignment
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Name", width=180)
        self.tree.column("Age", width=70, anchor="center")
        self.tree.column("Gender", width=90, anchor="center")
        self.tree.column("Address", width=200)
        self.tree.column("Shelter", width=150)
        self.tree.column("Status", width=100, anchor="center")
        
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
            
        rows = self.service.get_all_victims()
        
        # Insert rows with alternating colors
        for idx, row in enumerate(rows):
            display_row = list(row)
            if display_row[5] is None:
                display_row[5] = "Unassigned"
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=tuple(display_row), tags=(tag,))

    def open_add_dialog(self):
        AddVictimDialog(self.parent, self.service, self.load_data)

class AddVictimDialog(tk.Toplevel):
    def __init__(self, parent, service, on_close_callback):
        super().__init__()
        self.service = service
        self.shelter_service = ShelterService()
        self.on_close_callback = on_close_callback
        self.title("Register Victim")
        self.geometry("450x600")
        self.configure(bg=Styles.BACKGROUND_COLOR)
        self.setup_form()

    def setup_form(self):
        frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Full Name", **Styles.LABEL_STYLE).pack(anchor="w")
        self.name_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.name_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Age", **Styles.LABEL_STYLE).pack(anchor="w")
        self.age_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.age_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Gender", **Styles.LABEL_STYLE).pack(anchor="w")
        self.gender_combo = ttk.Combobox(frame, values=["Male", "Female", "Other"])
        self.gender_combo.pack(fill="x", pady=5)

        tk.Label(frame, text="Address", **Styles.LABEL_STYLE).pack(anchor="w")
        self.addr_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.addr_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Assign Shelter", **Styles.LABEL_STYLE).pack(anchor="w")
        
        # Load Shelters via Service
        self.shelters = self.shelter_service.get_active_shelters_for_dropdown()
        shelter_names = [f"{s[1]} (ID: {s[0]})" for s in self.shelters]
        self.shelter_combo = ttk.Combobox(frame, values=shelter_names)
        self.shelter_combo.pack(fill="x", pady=5)

        tk.Label(frame, text="Medical Needs", **Styles.LABEL_STYLE).pack(anchor="w")
        self.med_text = tk.Text(frame, height=3, width=40)
        self.med_text.pack(fill="x", pady=5)
        
        tk.Label(frame, text="Contact Number", **Styles.LABEL_STYLE).pack(anchor="w")
        self.contact_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.contact_entry.pack(fill="x", pady=5)

        submit_btn = tk.Button(frame, text="Register", command=self.save_victim, **Styles.BUTTON_STYLE)
        submit_btn.pack(pady=20, fill="x")

    def save_victim(self):
        name = self.name_entry.get()
        age = self.age_entry.get()
        gender = self.gender_combo.get()
        addr = self.addr_entry.get()
        shelter_str = self.shelter_combo.get()
        med = self.med_text.get("1.0", "end-1c")
        contact = self.contact_entry.get()

        if not (name and age):
            messagebox.showwarning("Validation", "Name and Age are required.")
            return

        shelter_id = None
        if shelter_str:
            import re
            match = re.search(r"\(ID: (\d+)\)", shelter_str)
            if match:
                shelter_id = int(match.group(1))

        if self.service.add_victim(name, age, gender, addr, shelter_id, med, contact):
            messagebox.showinfo("Success", "Victim registered successfully.")
            self.on_close_callback()
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to register victim.")
