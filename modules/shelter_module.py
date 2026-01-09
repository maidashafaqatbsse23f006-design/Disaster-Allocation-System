import tkinter as tk
from tkinter import ttk, messagebox
from services.shelter_service import ShelterService
from services.disaster_service import DisasterService
from styles import Styles

class ShelterView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Styles.BACKGROUND_COLOR)
        self.parent = parent
        self.service = ShelterService()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        header_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        header_frame.pack(fill="x", pady=10)
        
        tk.Label(header_frame, text="Shelter Management", font=Styles.TITLE_FONT, bg=Styles.BACKGROUND_COLOR, fg=Styles.PRIMARY_COLOR).pack(side="left")
        
        add_btn = tk.Button(header_frame, text="+ New Shelter", command=self.open_add_dialog, **Styles.BUTTON_STYLE)
        add_btn.pack(side="right")

        columns = ("ID", "Name", "Location", "Capacity", "Occupancy", "Status", "Disaster")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        
        # Configure column widths and alignment
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Name", width=150)
        self.tree.column("Location", width=180)
        self.tree.column("Capacity", width=100, anchor="center")
        self.tree.column("Occupancy", width=100, anchor="center")
        self.tree.column("Status", width=100, anchor="center")
        self.tree.column("Disaster", width=120)
        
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
            
        rows = self.service.get_all_shelters()
        
        # Insert rows with alternating colors
        for idx, row in enumerate(rows):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=tuple(row), tags=(tag,))

    def open_add_dialog(self):
        AddShelterDialog(self.parent, self.service, self.load_data)

class AddShelterDialog(tk.Toplevel):
    def __init__(self, parent, service, on_close_callback):
        super().__init__()
        self.service = service
        self.disaster_service = DisasterService()
        self.on_close_callback = on_close_callback
        self.title("Register New Shelter")
        self.geometry("400x400")
        self.configure(bg=Styles.BACKGROUND_COLOR)
        self.setup_form()

    def setup_form(self):
        frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Shelter Name", **Styles.LABEL_STYLE).pack(anchor="w")
        self.name_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.name_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Location", **Styles.LABEL_STYLE).pack(anchor="w")
        self.loc_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.loc_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Capacity", **Styles.LABEL_STYLE).pack(anchor="w")
        self.cap_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.cap_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Status", **Styles.LABEL_STYLE).pack(anchor="w")
        self.status_var = tk.StringVar(value="Active")
        self.status_combo = ttk.Combobox(frame, textvariable=self.status_var, values=["Active", "Inactive", "Full"])
        self.status_combo.pack(fill="x", pady=5)

        tk.Label(frame, text="Assign to Disaster", **Styles.LABEL_STYLE).pack(anchor="w")
        self.disaster_var = tk.StringVar()
        self.disaster_combo = ttk.Combobox(frame, textvariable=self.disaster_var, state="readonly")
        
        # Load disasters
        disasters = self.disaster_service.get_disasters_for_dropdown()
        self.disaster_map = {f"{d[1]} (ID: {d[0]})": d[0] for d in disasters}
        self.disaster_combo['values'] = list(self.disaster_map.keys())
        self.disaster_combo.pack(fill="x", pady=5)

        submit_btn = tk.Button(frame, text="Save Shelter", command=self.save_shelter, **Styles.BUTTON_STYLE)
        submit_btn.pack(pady=20, fill="x")

    def save_shelter(self):
        name = self.name_entry.get()
        loc = self.loc_entry.get()
        cap = self.cap_entry.get()
        status = self.status_var.get()
        disaster_selection = self.disaster_var.get()
        
        disaster_id = self.disaster_map.get(disaster_selection)
        if not disaster_id:
            messagebox.showwarning("Validation", "Please select a valid disaster.")
            return

        if not (name and loc and cap):
            messagebox.showwarning("Validation", "Please fill all required fields.")
            return
        
        try:
            cap = int(cap)
        except ValueError:
            messagebox.showerror("Error", "Capacity must be a number.")
            return

        if self.service.add_shelter(name, loc, cap, status, disaster_id):
            messagebox.showinfo("Success", "Shelter registered successfully.")
            self.on_close_callback()
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to register shelter.")
