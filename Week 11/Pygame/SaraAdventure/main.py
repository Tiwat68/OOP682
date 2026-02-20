import pygame
import sys
from Chars.sara import Hero

class SaraAdventure(object):
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((400, 300))
        self.caption = "Sara's Adventure"
        self.hero = Hero('Sara', "Sara/sara-cal1.png", 50, 50)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 24)
        pygame.display.set_caption(self.caption)
        
    def handle_close(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit() # ปิด pygame
                sys.exit()    # ปิดโปรแกรม (แก้จาก sys.quit)
                
    def draw_text(self, text, position, color=(0, 0, 0)):
        text_surface = self.font.render(text, True, color)
        self.screen.blit(text_surface, position)
            
    def start(self):
        # ใช้ clock.tick() ในการหาค่าเวลาที่ผ่านไปในแต่ละเฟรมจะแม่นยำกว่า
        while True:
            # dt คือ delta time (เวลาที่ผ่านไปในเฟรมนี้ หน่วยเป็นมิลลิวินาที)
            dt = self.clock.tick(60) 
            
            self.handle_close() # <--- ต้องเรียกใช้ดักเหตุการณ์ปิดหน้าต่าง
            self.hero.handle_input()
            self.screen.fill((255, 255, 255))
            self.draw_text("Welcome to Sara's Adventure!", (100, 100))
            
            # ส่งค่าเวลาที่ผ่านไปให้ hero อัปเดตแอนิเมชั่น
            self.hero.update(dt)
            self.hero.draw(self.screen)
            
            pygame.display.flip()

if __name__ == "__main__":
    game = SaraAdventure()
    game.start()