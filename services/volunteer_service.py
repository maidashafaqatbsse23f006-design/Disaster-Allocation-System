from db_config import DBConnection

class VolunteerService:
    def get_all_volunteers(self):
        query = """
        SELECT v.VolunteerID, v.FullName, v.ContactNumber, v.Skills, v.Availability, t.TeamName
        FROM Volunteers v
        LEFT JOIN Teams t ON v.TeamID = t.TeamID
        """
        return DBConnection.fetch_all(query)

    def add_volunteer(self, name, contact, skills, avail):
        query = "INSERT INTO Volunteers (FullName, ContactNumber, Skills, Availability) VALUES (?, ?, ?, ?)"
        params = (name, contact, skills, avail)
        return DBConnection.execute_query(query, params)
