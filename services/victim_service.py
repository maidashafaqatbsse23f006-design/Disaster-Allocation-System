from db_config import DBConnection

class VictimService:
    def get_all_victims(self):
        query = """
        SELECT v.VictimID, v.FullName, v.Age, v.Gender, v.Address, s.Name, v.Status 
        FROM Victims v 
        LEFT JOIN Shelters s ON v.ShelterID = s.ShelterID
        """
        return DBConnection.fetch_all(query)

    def add_victim(self, name, age, gender, addr, shelter_id, med_needs, contact):
        query = "INSERT INTO Victims (FullName, Age, Gender, Address, ShelterID, MedicalNeeds, ContactNumber) VALUES (?, ?, ?, ?, ?, ?, ?)"
        params = (name, age, gender, addr, shelter_id, med_needs, contact)
        return DBConnection.execute_query(query, params)
