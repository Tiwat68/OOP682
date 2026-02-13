#ISP Interface Segregation Principle

#GOOD IDEA
from abc import ABC, abstractmethod

class Printer:
    @abstractmethod
    def print(self, document):
        pass
    
class Scanner:  
    @abstractmethod
    def scan(self, document):
        pass
    
class Fax:
    @abstractmethod
    def fax(self, document):
        pass
    
class MultiFunctionPrinter(Printer, Scanner, Fax):#เครื่องพิมพ์มัลติฟังก์ชัน
    def print(self, document):
        print("Printing document...")
        
    def scan(self, document):
        print("Scanning document...")
        
    def fax(self, document):
        print("Faxing document...")