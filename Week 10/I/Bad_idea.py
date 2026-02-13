#ISP - Interface Segregation Principle
#กล่าวว่า "คลาสลูกที่ไม่ควรจะถูกบังคับให้พึ่งพาอินเตอร์เฟฟสที่ไม่ต้องใฃ้"

#bad Idea
class Machine:
    def print(self,document):
        pass
    
    def scan(self,document):
        pass
    
    def fax(self,document):
        pass
    
class  OldFashionedPrinter(Machine): #เครื่องพิมพ์แบบเก่า
    def print(self,document):
        print("Printing document...")
    
    def scan(self,document):
        raise NotImplementedError("This printer does not support scanning")
    
    def fax(self,document):
        raise NotImplementedError("This printer does not support faxing")
