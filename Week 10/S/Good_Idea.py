#Single Responsibility Principle example (SRP) = S
#good Idea

class PDFRepoetgenerator:
    def __init__(self,data):
        self.data = data
        
    def generate(self):
        pass
        
class ExcelReportGenerator:
    def __init__(self,data):
        self.data = data
        
    def generate(self):
        pass
    
class Email_Sender:
    def __init__(self,data):
        self.data = data
    
    def send(self):
        pass