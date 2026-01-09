from db_config import DBConnection

class TeamService:
    @staticmethod
    def get_all_teams():
        conn = DBConnection.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.TeamID, t.TeamName, 
                   ISNULL(d.Type + ' - ' + d.Location, 'Not Assigned') as DisasterInfo,
                   t.CreatedDate
            FROM Teams t
            LEFT JOIN Disasters d ON t.DisasterID = d.DisasterID
            ORDER BY t.TeamID DESC
        """)
        rows = cursor.fetchall()
        cursor.close()
        return rows

    @staticmethod
    def add_team(team_name, disaster_id=None):
        conn = DBConnection.get_connection()
        cursor = conn.cursor()
        if disaster_id:
            cursor.execute("INSERT INTO Teams (TeamName, DisasterID) VALUES (?, ?)", (team_name, disaster_id))
        else:
            cursor.execute("INSERT INTO Teams (TeamName) VALUES (?)", (team_name,))
        conn.commit()
        cursor.close()

    @staticmethod
    def update_team(team_id, team_name, disaster_id=None):
        conn = DBConnection.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE Teams SET TeamName = ?, DisasterID = ? WHERE TeamID = ?", 
                      (team_name, disaster_id, team_id))
        conn.commit()
        cursor.close()

    @staticmethod
    def delete_team(team_id):
        conn = DBConnection.get_connection()
        cursor = conn.cursor()
        # First, unassign volunteers from this team
        cursor.execute("UPDATE Volunteers SET TeamID = NULL WHERE TeamID = ?", (team_id,))
        # Then delete the team
        cursor.execute("DELETE FROM Teams WHERE TeamID = ?", (team_id,))
        conn.commit()
        cursor.close()

    @staticmethod
    def get_disasters_for_dropdown():
        """Get list of disasters for dropdown selection"""
        conn = DBConnection.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DisasterID, Type + ' - ' + Location as DisplayName FROM Disasters ORDER BY Date DESC")
        rows = cursor.fetchall()
        cursor.close()
        return rows
