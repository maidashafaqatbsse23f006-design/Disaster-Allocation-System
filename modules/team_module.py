import tkinter as tk
from tkinter import ttk, messagebox
from services.team_service import TeamService
from styles import Styles

class TeamView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Styles.BACKGROUND_COLOR)
        self.parent = parent
        self.service = TeamService()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        # Header
        header = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        header.pack(fill="x", pady=10)
        tk.Label(header, text="Team Management", **Styles.TITLE_LABEL_STYLE).pack(side="left")
        tk.Button(header, text="+ Add Team", command=self.add_team, **Styles.BUTTON_STYLE).pack(side="right")

        # Table
        columns = ("ID", "Team Name", "Assigned Disaster", "Created Date")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        
        # Configure column widths and alignment
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Team Name", width=200)
        self.tree.column("Assigned Disaster", width=250)
        self.tree.column("Created Date", width=150, anchor="center")
        
        for col in columns:
            self.tree.heading(col, text=col)
        
        # Apply improved styling
        Styles.configure_treeview(self.tree)
        
        self.tree.pack(fill="both", expand=True, pady=10)

        # Action Buttons
        action_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        action_frame.pack(fill="x", pady=10)
        
        tk.Button(action_frame, text="Edit", command=self.edit_team, **Styles.BUTTON_STYLE).pack(side="left", padx=5)
        tk.Button(action_frame, text="Delete", command=self.delete_team, bg=Styles.ERROR_COLOR, fg="white", 
                 font=Styles.BUTTON_FONT, bd=0, padx=20, pady=10).pack(side="left", padx=5)

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        rows = self.service.get_all_teams()
        # Insert rows with alternating colors
        for idx, row in enumerate(rows):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=row, tags=(tag,))

    def add_team(self):
        TeamFormDialog(self, None, self.load_data)

    def edit_team(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a team to edit")
            return
        
        item = self.tree.item(selected[0])
        team_data = item['values']
        TeamFormDialog(self, team_data, self.load_data)

    def delete_team(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a team to delete")
            return
        
        item = self.tree.item(selected[0])
        team_id = item['values'][0]
        
        confirm = messagebox.askyesno("Confirm Delete", 
                                     f"Are you sure you want to delete team '{item['values'][1]}'?\n\nAll volunteers will be unassigned from this team.")
        if confirm:
            try:
                self.service.delete_team(team_id)
                messagebox.showinfo("Success", "Team deleted successfully")
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete team: {e}")


class TeamFormDialog(tk.Toplevel):
    def __init__(self, parent, team_data, callback):
        super().__init__(parent)
        self.team_data = team_data
        self.callback = callback
        self.service = TeamService()
        
        self.title("Add Team" if not team_data else "Edit Team")
        self.geometry("500x300")
        self.configure(bg=Styles.BACKGROUND_COLOR)
        self.resizable(False, False)
        
        self.setup_form()
        
        if team_data:
            self.populate_form()

    def setup_form(self):
        form_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR, padx=30, pady=30)
        form_frame.pack(fill="both", expand=True)

        # Team Name
        tk.Label(form_frame, text="Team Name:", **Styles.LABEL_STYLE).grid(row=0, column=0, sticky="w", pady=10)
        self.name_entry = tk.Entry(form_frame, width=30, **Styles.ENTRY_STYLE)
        self.name_entry.grid(row=0, column=1, pady=10)

        # Disaster Assignment (Optional)
        tk.Label(form_frame, text="Assign to Disaster:", **Styles.LABEL_STYLE).grid(row=1, column=0, sticky="w", pady=10)
        
        # Get disasters for dropdown
        disasters = self.service.get_disasters_for_dropdown()
        disaster_options = ["None (Unassigned)"] + [f"{d[0]} - {d[1]}" for d in disasters]
        
        self.disaster_var = tk.StringVar(value="None (Unassigned)")
        self.disaster_dropdown = ttk.Combobox(form_frame, textvariable=self.disaster_var, 
                                             values=disaster_options, state="readonly", width=28)
        self.disaster_dropdown.grid(row=1, column=1, pady=10)

        # Buttons
        btn_frame = tk.Frame(form_frame, bg=Styles.BACKGROUND_COLOR)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        tk.Button(btn_frame, text="Save", command=self.save, **Styles.BUTTON_STYLE).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Cancel", command=self.destroy, bg="#666", fg="white", 
                 font=Styles.BUTTON_FONT, bd=0, padx=20, pady=10).pack(side="left", padx=10)

    def populate_form(self):
        """Populate form with existing team data"""
        self.name_entry.insert(0, self.team_data[1])
        
        # Set disaster dropdown
        disaster_info = self.team_data[2]
        if disaster_info and disaster_info != "Not Assigned":
            self.disaster_var.set(disaster_info)
        else:
            self.disaster_var.set("None (Unassigned)")

    def save(self):
        team_name = self.name_entry.get().strip()
        
        if not team_name:
            messagebox.showerror("Validation Error", "Team name is required")
            return
        
        # Parse disaster ID from dropdown
        disaster_selection = self.disaster_var.get()
        disaster_id = None
        if disaster_selection != "None (Unassigned)":
            try:
                disaster_id = int(disaster_selection.split(" - ")[0])
            except:
                pass
        
        try:
            if self.team_data:
                # Update existing team
                team_id = self.team_data[0]
                self.service.update_team(team_id, team_name, disaster_id)
                messagebox.showinfo("Success", "Team updated successfully")
            else:
                # Add new team
                self.service.add_team(team_name, disaster_id)
                messagebox.showinfo("Success", "Team added successfully")
            
            self.callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save team: {e}")
