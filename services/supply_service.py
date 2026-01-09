from db_config import DBConnection

class SupplyService:
    def get_all_supplies(self):
        query = """
        SELECT sp.SupplyID, sp.ItemName, sp.Category, sp.Quantity, sp.Unit, 
               COALESCE(s.Name, sp.Location) as LocationInfo
        FROM Supplies sp
        LEFT JOIN Shelters s ON sp.AllocatedToShelterID = s.ShelterID
        """
        return DBConnection.fetch_all(query)

    def add_supply(self, item, cat, qty, unit, custom_loc, shelter_id):
        query = "INSERT INTO Supplies (ItemName, Category, Quantity, Unit, Location, AllocatedToShelterID) VALUES (?, ?, ?, ?, ?, ?)"
        params = (item, cat, qty, unit, custom_loc, shelter_id)
        return DBConnection.execute_query(query, params)
