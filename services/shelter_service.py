from db_config import DBConnection

class ShelterService:
    def get_all_shelters(self):
        # Join with Disasters to get Disaster Type name if needed, but for now just ID is fine or we can join
        # Let's join to show disaster type name in the view if possible, or just ID. 
        # For simplicity in view, let's fetch DisasterID.
        query = "SELECT s.ShelterID, s.Name, s.Location, s.Capacity, s.Occupancy, s.Status, d.Type FROM Shelters s LEFT JOIN Disasters d ON s.DisasterID = d.DisasterID"
        return DBConnection.fetch_all(query)

    def get_active_shelters_for_dropdown(self):
        """Returns list of active shelters with available space."""
        return DBConnection.fetch_all("SELECT ShelterID, Name FROM Shelters WHERE Status != 'Full'")
        
    def get_all_shelters_simple(self):
        """Returns simple ID and Name for all shelters."""
        return DBConnection.fetch_all("SELECT ShelterID, Name FROM Shelters")

    def add_shelter(self, name, loc, cap, status, disaster_id):
        query = "INSERT INTO Shelters (Name, Location, Capacity, Status, DisasterID) VALUES (?, ?, ?, ?, ?)"
        params = (name, loc, cap, status, disaster_id)
        return DBConnection.execute_query(query, params)
