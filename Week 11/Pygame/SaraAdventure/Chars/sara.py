import pygame
from pygame.sprite import Sprite

class Hero(Sprite):
    def __init__(self, name, filename, x, y, rows=2, cols=3, width=34, height=56):
        super().__init__()
        self.elapsed_time = 0
        self.name = name
        self.sheet = pygame.image.load(filename).convert_alpha()
        
        self.row = 0
        self.col = 0
        self.rect = pygame.Rect(x, y, width, height)
        self.sound = pygame.mixer.Sound("Sara/swish-1.wav")
        
    def act(self):
        self.sound.play()

    def update(self, elapesed_time):
        self.elapsed_time += elapesed_time
        if self.elapsed_time >= 100: # เปลี่ยนจาก 1000 เป็น 100-200 จะดูเป็นธรรมชาติกว่า
            self.elapsed_time = 0    # <--- ต้อง Reset ค่ากลับเป็น 0 ที่นี่!
            
            self.col = (self.col + 1) % 3
            if self.col == 0:
                self.row = (self.row + 1) % 2
                
    def handle_input(self):
        key = pygame.key.get_pressed()
        if key[pygame.K_LEFT]: self.left()
        if key[pygame.K_RIGHT]: self.right()
        if key[pygame.K_UP]: self.up()
        if key[pygame.K_DOWN]: self.down()
            
    def left(self):
        self.rect.x -= 5
        self.row = 1 # เปลี่ยนเป็นแถวที่ 1 (เดินซ้าย)
        
    def right(self):
        self.rect.x += 5
        self.row = 0 # เปลี่ยนเป็นแถวที่ 0 (เดินขวา)
    
    def up(self):
        self.rect.y -= 5
        self.row = 0 # เปลี่ยนเป็นแถวที่ 0 (เดินขวา)
    def down(self): 
        self.rect.y += 5
        self.row = 1 # เปลี่ยนเป็นแถวที่ 1 (เดินซ้าย)

    def draw(self, surface):
        frame = self.sheet.subsurface(
                    self.col * self.rect.width, 
                    self.row * self.rect.height, 
                    self.rect.width, self.rect.height)
        surface.blit(frame, self.rect)
