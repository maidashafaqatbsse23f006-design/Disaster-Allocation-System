import tkinter as tk
from tkinter import ttk, messagebox
from services.disaster_service import DisasterService
from styles import Styles

class DisasterView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Styles.BACKGROUND_COLOR)
        self.parent = parent
        self.service = DisasterService()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        header_frame.pack(fill="x", pady=10)
        
        tk.Label(header_frame, text="Disaster Management", font=Styles.TITLE_FONT, bg=Styles.BACKGROUND_COLOR, fg=Styles.PRIMARY_COLOR).pack(side="left")
        
        add_btn = tk.Button(header_frame, text="+ New Disaster", command=self.open_add_dialog, **Styles.BUTTON_STYLE)
        add_btn.pack(side="right")

        # Table/Treeview
        columns = ("ID", "Type", "Location", "Date", "Severity")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        
        # Configure column widths and headings
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Type", width=150)
        self.tree.column("Location", width=200)
        self.tree.column("Date", width=120, anchor="center")
        self.tree.column("Severity", width=120, anchor="center")
        
        for col in columns:
            self.tree.heading(col, text=col)
        
        # Apply improved styling
        Styles.configure_treeview(self.tree)
            
        self.tree.pack(fill="both", expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.tree, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        rows = self.service.get_all_disasters()
        
        # Insert rows with alternating colors
        for idx, row in enumerate(rows):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=tuple(row), tags=(tag,))

    def open_add_dialog(self):
        AddDisasterDialog(self.parent, self.service, self.load_data)

class AddDisasterDialog(tk.Toplevel):
    def __init__(self, parent, service, on_close_callback):
        super().__init__()
        self.service = service
        self.on_close_callback = on_close_callback
        self.title("Register New Disaster")
        self.geometry("400x500")
        self.configure(bg=Styles.BACKGROUND_COLOR)
        
        self.setup_form()

    def setup_form(self):
        frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Disaster Type", **Styles.LABEL_STYLE).pack(anchor="w")
        self.type_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.type_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Location", **Styles.LABEL_STYLE).pack(anchor="w")
        self.loc_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.loc_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Date (YYYY-MM-DD)", **Styles.LABEL_STYLE).pack(anchor="w")
        self.date_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.date_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Severity", **Styles.LABEL_STYLE).pack(anchor="w")
        self.severity_var = tk.StringVar()
        self.severity_combo = ttk.Combobox(frame, textvariable=self.severity_var, values=["Low", "Medium", "High", "Critical"])
        self.severity_combo.pack(fill="x", pady=5)
        
        tk.Label(frame, text="Description", **Styles.LABEL_STYLE).pack(anchor="w")
        self.desc_text = tk.Text(frame, height=5, width=40)
        self.desc_text.pack(fill="x", pady=5)

        submit_btn = tk.Button(frame, text="Save Disaster", command=self.save_disaster, **Styles.BUTTON_STYLE)
        submit_btn.pack(pady=20, fill="x")

    def save_disaster(self):
        dtype = self.type_entry.get()
        loc = self.loc_entry.get()
        date = self.date_entry.get()
        severity = self.severity_var.get()
        desc = self.desc_text.get("1.0", "end-1c")

        if not (dtype and loc and date and severity):
            messagebox.showwarning("Validation", "Please fill all required fields.")
            return

        if self.service.add_disaster(dtype, loc, desc, date, severity):
            messagebox.showinfo("Success", "Disaster registered successfully.")
            self.on_close_callback()
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to register disaster.")
