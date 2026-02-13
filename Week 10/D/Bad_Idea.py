#D Dependency Inversion Principle example (DIP) = D
#BAD idea

class app:
    def __init__(self):
        self.database = MySQLDatabase()
        
    def get_data(self):
        self.db.query("SELECT * FROM data")
        return self.db.fetch_results()
    
class MySQLDatabase:
    def save(self,data):
        print   ("Saving data to MySQL Database")
       
    
app = app()
print(app.get_data())  # Output: Data from MySQL Database



