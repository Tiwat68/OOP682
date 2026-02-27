import pygame
from pygame.sprite import Sprite


class Hero(Sprite):
    # row ของแต่ละทิศทางใน spritesheet (4 rows × 3 cols)
    ROW_DOWN  = 0   # เดินลง  (หันหน้าเข้าหาผู้เล่น)
    ROW_UP    = 1   # เดินขึ้น (หันหลัง)
    ROW_LEFT  = 2   # เดินซ้าย
    ROW_RIGHT = 3   # เดินขวา

    def __init__(self, name, filename, x, y,
                 rows=4, cols=3,
                 display_w=48, display_h=64):
        """
        rows, cols   : layout ของ spritesheet (default 4×3)
        display_w/h  : ขนาดที่แสดงผลบนหน้าจอ
        """
        super().__init__()
        self.elapsed_time = 0
        self.name = name

        self.sheet = pygame.image.load(filename).convert_alpha()

        # คำนวณขนาดเฟรมจริงจาก sheet
        sheet_w, sheet_h = self.sheet.get_size()
        self.frame_w = sheet_w // cols
        self.frame_h = sheet_h // rows
        self.rows = rows
        self.cols = cols

        # ขนาดแสดงผล
        self.display_w = display_w
        self.display_h = display_h

        self.row = self.ROW_DOWN   # เริ่มต้นหันหน้าลง
        self.col = 0               # เฟรมแรก
        self._moving = False       # กำลังเดินอยู่ไหม

        self.rect = pygame.Rect(x, y, display_w, display_h)
        self.speed = 3

    # ------------------------------------------------------------------

    def update(self, elapsed_time):
        self.elapsed_time += elapsed_time
        if self.elapsed_time >= 120:
            self.elapsed_time = 0
            if self._moving:
                self.col = (self.col + 1) % self.cols
            else:
                self.col = 0   # idle → แสดงเฟรมแรกเสมอ
        self._moving = False    # reset ทุกเฟรม (handle_input จะ set กลับ)

    def handle_input(self):
        key = pygame.key.get_pressed()
        moved = False
        if key[pygame.K_LEFT]  or key[pygame.K_a]: self.left();  moved = True
        if key[pygame.K_RIGHT] or key[pygame.K_d]: self.right(); moved = True
        if key[pygame.K_UP]    or key[pygame.K_w]: self.up();    moved = True
        if key[pygame.K_DOWN]  or key[pygame.K_s]: self.down();  moved = True
        self._moving = moved

    def left(self):
        self.rect.x -= self.speed
        self.row = self.ROW_LEFT

    def right(self):
        self.rect.x += self.speed
        self.row = self.ROW_RIGHT

    def up(self):
        self.rect.y -= self.speed
        self.row = self.ROW_UP

    def down(self):
        self.rect.y += self.speed
        self.row = self.ROW_DOWN

    def draw(self, surface: pygame.Surface):
        # ตัดเฟรมตามขนาดจริง
        frame = self.sheet.subsurface(
            pygame.Rect(
                self.col * self.frame_w,
                self.row * self.frame_h,
                self.frame_w,
                self.frame_h,
            )
        )
        # Scale ลงเป็นขนาด display
        scaled = pygame.transform.smoothscale(frame, (self.display_w, self.display_h))
        surface.blit(scaled, self.rect)
