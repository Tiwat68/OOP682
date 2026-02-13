#Open/Close Principle OCP = O

from abc import abstractmethod
#Good Idea
class Shape:
    @abstractmethod
    def area(self):
        pass
    
class Circle(Shape):
    def __init__(self,radius):
        self.radius = radius
        
    def area(self):
        return 3.14 * self.radius * self.radius
    
class Rectangle(Shape):
    def __init__(self,width,height):
        self.width = width
        self.height = height
        
    def area(self):
        return self.width * self.height
    
    
def calculate_area(shapes):
    return shapes.area
    