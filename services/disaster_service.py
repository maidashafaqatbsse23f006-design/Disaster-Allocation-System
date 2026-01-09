from db_config import DBConnection

class DisasterService:
    def get_all_disasters(self):
        query = "SELECT DisasterID, Type, Location, Date, Severity FROM Disasters"
        return DBConnection.fetch_all(query)

    def add_disaster(self, dtype, loc, desc, date, severity):
        query = "INSERT INTO Disasters (Type, Location, Description, Date, Severity) VALUES (?, ?, ?, ?, ?)"
        params = (dtype, loc, desc, date, severity)
        return DBConnection.execute_query(query, params)

    def get_disasters_for_dropdown(self):
        """Returns list of disasters for dropdown (ID, Type)."""
        return DBConnection.fetch_all("SELECT DisasterID, Type FROM Disasters")
