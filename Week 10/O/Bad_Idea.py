#Bad Example of violating Open/Closed Principle
class circle:
    def __init__(self,radius):
        self.radius = radius
        
class Rectangle:
    def __init__(self,width,height):
        self.width = width
        self.height = height
        
        
def calculate_area(shapes):
    total_area = 0
    for shape in shapes:
        if isinstance(shape,circle):
            total_area += 3.14 * shape.radius * shape.radius
        elif isinstance(shape,Rectangle):
            total_area += shape.width * shape.height
    return total_area