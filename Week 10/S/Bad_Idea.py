#Single Responsibility Principle example (SRP) = S
#Bad Idea A class
class ReportGenerator:
    def __init__(self,data):
        self.data = data
        
    def generate_pdf(self):
        pass
    
    def send_email(self):
        pass
    
    def generate_excel(self):
        pass