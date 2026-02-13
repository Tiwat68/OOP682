#Liskov Subtitution Principle example (LSP) = L
#Bad Idea
class Rectangle:
    def __init__(self,width,height):
        self.width = width
        self.height = height
        
    def set_width(self,width):
        self.width = width
        
    def set_height(self,height):
        self.height = height
        
class Square(Rectangle):
    def __init__(self,side):
        super().__init__(side,side)
        
    def set_width(self,width):
        self.width = width
        self.height = width
        
    def set_height(self,height):
        self.height = height
        self.width = height
        
def reseize_rectangle(rectangle,new_width,new_height):
    rectangle.set_width(new_width)
    rectangle.set_height(new_height)
    return rectangle.width * rectangle.height

rect = Rectangle(2,3)
print(reseize_rectangle(rect,4,5))  # Output: 20
sq = Square(4)
print(reseize_rectangle(sq,4,5))    # Output: 25 (unexpected)