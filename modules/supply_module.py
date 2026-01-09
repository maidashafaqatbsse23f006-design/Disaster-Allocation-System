import tkinter as tk
from tkinter import ttk, messagebox
from services.supply_service import SupplyService
from services.shelter_service import ShelterService
from styles import Styles

class SupplyView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Styles.BACKGROUND_COLOR)
        self.parent = parent
        self.service = SupplyService()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        header_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        header_frame.pack(fill="x", pady=10)
        
        tk.Label(header_frame, text="Supply Inventory", font=Styles.TITLE_FONT, bg=Styles.BACKGROUND_COLOR, fg=Styles.PRIMARY_COLOR).pack(side="left")
        
        add_btn = tk.Button(header_frame, text="+ Add Supply", command=self.open_add_dialog, **Styles.BUTTON_STYLE)
        add_btn.pack(side="right")

        columns = ("ID", "Item", "Category", "Quantity", "Unit", "Location/Shelter")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        
        # Configure column widths and alignment
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Item", width=180)
        self.tree.column("Category", width=120)
        self.tree.column("Quantity", width=100, anchor="center")
        self.tree.column("Unit", width=80, anchor="center")
        self.tree.column("Location/Shelter", width=180)
        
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
            
        rows = self.service.get_all_supplies()
        
        # Insert rows with alternating colors
        for idx, row in enumerate(rows):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=tuple(row), tags=(tag,))

    def open_add_dialog(self):
        AddSupplyDialog(self.parent, self.service, self.load_data)

class AddSupplyDialog(tk.Toplevel):
    def __init__(self, parent, service, on_close_callback):
        super().__init__()
        self.service = service
        self.shelter_service = ShelterService()
        self.on_close_callback = on_close_callback
        self.title("Add Supplies")
        self.geometry("400x500")
        self.configure(bg=Styles.BACKGROUND_COLOR)
        self.setup_form()

    def setup_form(self):
        frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Item Name", **Styles.LABEL_STYLE).pack(anchor="w")
        self.item_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.item_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Category", **Styles.LABEL_STYLE).pack(anchor="w")
        self.cat_combo = ttk.Combobox(frame, values=["Food", "Water", "Medical", "Clothing", "Equipment"])
        self.cat_combo.pack(fill="x", pady=5)

        tk.Label(frame, text="Quantity", **Styles.LABEL_STYLE).pack(anchor="w")
        self.qty_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.qty_entry.pack(fill="x", pady=5)
        
        tk.Label(frame, text="Unit (e.g. kg, boxes)", **Styles.LABEL_STYLE).pack(anchor="w")
        self.unit_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.unit_entry.pack(fill="x", pady=5)

        tk.Label(frame, text="Allocation (Optional: Select Shelter)", **Styles.LABEL_STYLE).pack(anchor="w")
        
        # Load Shelters via Service
        self.shelters = self.shelter_service.get_all_shelters_simple()
        shelter_names = ["None (General Stock)"] + [f"{s[1]} (ID: {s[0]})" for s in self.shelters]
        self.shelter_combo = ttk.Combobox(frame, values=shelter_names)
        self.shelter_combo.pack(fill="x", pady=5)
        self.shelter_combo.current(0)
        
        tk.Label(frame, text="Or Custom Location", **Styles.LABEL_STYLE).pack(anchor="w")
        self.loc_entry = tk.Entry(frame, **Styles.ENTRY_STYLE)
        self.loc_entry.pack(fill="x", pady=5)

        submit_btn = tk.Button(frame, text="Add Supply", command=self.save_supply, **Styles.BUTTON_STYLE)
        submit_btn.pack(pady=20, fill="x")

    def save_supply(self):
        item = self.item_entry.get()
        cat = self.cat_combo.get()
        qty = self.qty_entry.get()
        unit = self.unit_entry.get()
        shelter_str = self.shelter_combo.get()
        custom_loc = self.loc_entry.get()

        if not (item and qty):
            messagebox.showwarning("Validation", "Item Name and Quantity are required.")
            return

        shelter_id = None
        if shelter_str and "None" not in shelter_str:
            import re
            match = re.search(r"\(ID: (\d+)\)", shelter_str)
            if match:
                shelter_id = int(match.group(1))

        if self.service.add_supply(item, cat, qty, unit, custom_loc, shelter_id):
            messagebox.showinfo("Success", "Supply added successfully.")
            self.on_close_callback()
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to add supply.")
