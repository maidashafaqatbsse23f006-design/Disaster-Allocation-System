import tkinter as tk
from tkinter import ttk, messagebox
from services.report_service import ReportService
from services.disaster_service import DisasterService
from styles import Styles

class ReportsView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Styles.BACKGROUND_COLOR)
        self.parent = parent
        self.service = ReportService()
        self.disaster_service = DisasterService()
        self.setup_ui()

    def setup_ui(self):
        header = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        header.pack(fill="x", pady=10)
        tk.Label(header, text="Operational Reports", font=Styles.TITLE_FONT, bg=Styles.BACKGROUND_COLOR, fg=Styles.PRIMARY_COLOR).pack(side="left")

        # Disaster Report Section (Top) - With Manual ID Entry
        disaster_frame = tk.LabelFrame(self, text="Comprehensive Disaster Report", bg=Styles.BACKGROUND_COLOR, font=Styles.HEADER_FONT, padx=10, pady=10)
        disaster_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(disaster_frame, text="Enter Disaster ID:", **Styles.LABEL_STYLE).pack(side="left", padx=5)
        
        self.disaster_id_entry = tk.Entry(disaster_frame, width=20, **Styles.ENTRY_STYLE)
        self.disaster_id_entry.pack(side="left", padx=5)
        
        tk.Button(disaster_frame, text="Generate Report", command=self.generate_report, **Styles.BUTTON_STYLE).pack(side="left", padx=10)

        # Container for reports
        self.report_container = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        self.report_container.pack(fill="both", expand=True, pady=10)

        # 1. Shelter Occupancy Report
        self.create_report_card("Shelter Occupancy", self.get_shelter_stats)
        
        # 2. Supply Status
        self.create_report_card("Low Supplies Alert", self.get_supply_stats)
        
        # 3. Victim Stats
        self.create_report_card("Victim Statistics", self.get_victim_stats)

    def create_report_card(self, title, data_fetcher):
        card = tk.LabelFrame(self.report_container, text=title, bg="white", font=Styles.HEADER_FONT, padx=10, pady=10)
        card.pack(fill="x", pady=10, padx=20)
        
        columns, data = data_fetcher()
        
        tree = ttk.Treeview(card, columns=columns, show="headings", height=5)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Apply improved styling
        Styles.configure_treeview(tree)
        
        # Insert rows with alternating colors
        for idx, row in enumerate(data):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            tree.insert("", "end", values=row, tags=(tag,))
            
        tree.pack(fill="x")

    def get_shelter_stats(self):
        rows = self.service.get_shelter_stats()
        return ("Shelter Name", "Capacity", "Occupancy", "Available Slots"), rows

    def get_supply_stats(self):
        rows = self.service.get_supply_alerts()
        if not rows:
             return ("Item", "Category", "Quantity", "Location"), [("No Low Supplies to Report", "-", "-", "-")]
        return ("Item", "Category", "Quantity", "Location"), rows

    def get_victim_stats(self):
        row = self.service.get_victim_stats()
        if row:
             return ("Total Victims", "Unassigned Victims", "Marked Safe"), [row]
        return ("Total", "Unassigned", "Safe"), []

    def generate_report(self):
        id_str = self.disaster_id_entry.get().strip()
        if not id_str:
             messagebox.showwarning("Input Error", "Please enter a Disaster ID")
             return
            
        try:
            disaster_id = int(id_str)
        except ValueError:
            messagebox.showerror("Input Error", "Disaster ID must be a number")
            return

        data = self.service.get_disaster_report_data(disaster_id)
        
        if not data.get('disaster'):
             messagebox.showerror("Not Found", f"No disaster found with ID {disaster_id}")
             return
             
        ReportWindow(self, data)

class ReportWindow(tk.Toplevel):
    def __init__(self, parent, data):
        super().__init__()
        self.title("Disaster Report")
        self.geometry("800x600")
        self.configure(bg="white")
        
        text = tk.Text(self, font=("Consolas", 10), padx=20, pady=20)
        text.pack(fill="both", expand=True)
        
        # Format Report
        d = data['disaster']
        report = f"DISASTER REPORT\n"
        report += f"==================================================\n"
        report += f"Type: {d[0]}\nLocation: {d[1]}\nDate: {d[2]}\nSeverity: {d[3]}\nDescription: {d[4]}\n"
        report += f"==================================================\n\n"
        
        report += f"SHELTERS ({len(data['shelters'])})\n"
        report += f"--------------------------------------------------\n"
        for s in data['shelters']:
            report += f"- {s[1]} (ID: {s[0]})\n  Loc: {s[2]}, Cap: {s[3]}, Occ: {s[4]}, Status: {s[5]}\n"
        report += "\n"
        
        report += f"VICTIMS ({len(data['victims'])})\n"
        report += f"--------------------------------------------------\n"
        for v in data['victims']:
            report += f"- {v[0]}, Age: {v[1]}, Status: {v[3]} (ShelterID: {v[4]})\n"
        report += "\n"
        
        report += f"SUPPLIES\n"
        report += f"--------------------------------------------------\n"
        for s in data['supplies']:
            report += f"- {s[2]}x {s[0]} ({s[1]}) @ {s[3]}\n"
        report += "\n"

        report += f"TEAMS ({len(data['teams'])})\n"
        report += f"--------------------------------------------------\n"
        for t in data['teams']:
            report += f"- {t[1]} (ID: {t[0]})\n"
        report += "\n"
        
        report += f"VOLUNTEERS ({len(data['volunteers'])})\n"
        report += f"--------------------------------------------------\n"
        for v in data['volunteers']:
            report += f"- {v[0]}, Skill: {v[1]}, TeamID: {v[3]}\n"
            
        text.insert("1.0", report)
        text.config(state="disabled")
