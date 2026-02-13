#Liskov Subtitution Principle example (LSP) = L
#Good Idea
from abc import abstractmethod
class shape:
    @abstractmethod
    def resize(self, new_width, new_height):
        pass
    @abstractmethod
    def area(self):
        pass

class Rectangle(shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height
        
    def resize(self, new_width, new_height):
        self.width = new_width
        self.height = new_height
        
class Square(shape):
    def __init__(self, side):
        self.side = side
        
    def resize(self, new_width, new_height):
        self.side = new_width  # or new_height, since they should be equal
        
    def area(self):
        return self.side * self.side
        
def resize_shape(shape_obj, new_width, new_height):
    shape_obj.resize(new_width, new_height)
    return shape_obj.area()

rect = Rectangle(2, 3)
resize_shape(rect, 4, 5)  # Works as expected
print("Rectangle area:", rect.area())
square = Square(4)

