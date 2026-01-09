from db_config import DBConnection

class ReportService:
    def get_shelter_stats(self):
        query = "SELECT Name, Capacity, Occupancy, (Capacity - Occupancy) as Available FROM Shelters"
        return DBConnection.fetch_all(query)

    def get_supply_alerts(self):
        query = "SELECT ItemName, Category, Quantity, Location FROM Supplies WHERE Quantity < 50"
        return DBConnection.fetch_all(query)

    def get_victim_stats(self):
        query = """
        SELECT 
            (SELECT COUNT(*) FROM Victims) as TotalVictims,
            (SELECT COUNT(*) FROM Victims WHERE ShelterID IS NULL) as Unassigned,
            (SELECT COUNT(*) FROM Victims WHERE Status='Safe') as SafeVictims
        """
        return DBConnection.fetch_one(query)

    def get_disaster_report_data(self, disaster_id):
        data = {}
        
        # 1. Disaster Details
        data['disaster'] = DBConnection.fetch_one(
            "SELECT Type, Location, Date, Severity, Description FROM Disasters WHERE DisasterID = ?", 
            (disaster_id,)
        )
        
        # 2. Shelters
        data['shelters'] = DBConnection.fetch_all(
            "SELECT ShelterID, Name, Location, Capacity, Occupancy, Status FROM Shelters WHERE DisasterID = ?",
            (disaster_id,)
        )
        
        shelter_ids = [s[0] for s in data['shelters']]
        
        # 3. Victims (in these shelters)
        if shelter_ids:
            placeholders = ','.join('?' * len(shelter_ids))
            data['victims'] = DBConnection.fetch_all(
                f"SELECT FullName, Age, Gender, Status, ShelterID FROM Victims WHERE ShelterID IN ({placeholders})",
                tuple(shelter_ids)
            )
            
            # 4. Supplies (in these shelters)
            data['supplies'] = DBConnection.fetch_all(
                f"SELECT ItemName, Category, Quantity, Location FROM Supplies WHERE AllocatedToShelterID IN ({placeholders})",
                tuple(shelter_ids)
            )
        else:
            data['victims'] = []
            data['supplies'] = []
            
        # 5. Teams
        data['teams'] = DBConnection.fetch_all(
            "SELECT TeamID, TeamName FROM Teams WHERE DisasterID = ?",
            (disaster_id,)
        )
        
        team_ids = [t[0] for t in data['teams']]
        
        # 6. Volunteers (in these teams)
        if team_ids:
            placeholders = ','.join('?' * len(team_ids))
            data['volunteers'] = DBConnection.fetch_all(
                f"SELECT FullName, Skills, Availability, TeamID FROM Volunteers WHERE TeamID IN ({placeholders})",
                tuple(team_ids)
            )
        else:
            data['volunteers'] = []
            
        return data
