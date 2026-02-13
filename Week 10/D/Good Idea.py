#D Dependency Inversion Principle example (DIP) = D
#Good Idea
from abc import abstractmethod, ABC as abc


class DatabaseInterface(abc):
    @abstractmethod
    def save(self, data):
        pass
    
class MySQLDatabase(DatabaseInterface):
    def save(self, data):
        print("Saving data to MySQL Database")  
        
class App:  
    def __init__(self, database: DatabaseInterface):
        #app พึ่งพา database interface แทนที่จะพึ่งพา MySQLDatabase โดยตรง
        
        self.database = database
        
    def save_data(self, data):
        self.database.save("Some data")