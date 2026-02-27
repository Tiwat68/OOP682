import pygame


class Bullet(pygame.sprite.Sprite):
    """
    กระสุนดิน — Sarah ยิงออกไปในทิศที่กำลังหัน
    """

    COLOR       = (101, 67, 33)   # สีดิน (ช็อกโกแลต)
    COLOR_TRAIL = (180, 120, 60)  # สีแกนกลาง
    SPEED       = 8               # pixels ต่อ frame
    RADIUS      = 5               # ขนาด

    # ทิศทาง (row ของ sara.py)
    DIR_DOWN  = 0
    DIR_UP    = 1
    DIR_LEFT  = 2
    DIR_RIGHT = 3

    # vector ของแต่ละทิศทาง (dx, dy)
    _VEC: dict[int, tuple[int, int]] = {
        DIR_DOWN:  ( 0,  1),
        DIR_UP:    ( 0, -1),
        DIR_LEFT:  (-1,  0),
        DIR_RIGHT: ( 1,  0),
    }

    def __init__(self, x: int, y: int, direction: int):
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.direction = direction
        vec = self._VEC.get(direction, (1, 0))
        self.dx = vec[0] * self.SPEED
        self.dy = vec[1] * self.SPEED
        self.alive = True

    def update(self, screen_w: int, screen_h: int):
        """เลื่อนกระสุน และตรวจสอบขอบจอ"""
        self.x += self.dx
        self.y += self.dy
        if (self.x < 0 or self.x > screen_w or
                self.y < 0 or self.y > screen_h):
            self.alive = False

    def draw(self, surface: pygame.Surface):
        cx, cy = int(self.x), int(self.y)
        # วงนอก
        pygame.draw.circle(surface, self.COLOR, (cx, cy), self.RADIUS)
        # แกนกลางสว่าง
        pygame.draw.circle(surface, self.COLOR_TRAIL, (cx, cy), self.RADIUS - 2)
