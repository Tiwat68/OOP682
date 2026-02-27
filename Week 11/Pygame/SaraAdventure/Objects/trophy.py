import pygame


# รหัส tile index ของ Trophy ใน items layer
TROPHY_TILE_ID = 98


class Trophy(pygame.sprite.Sprite):
    """
    Trophy — ถ้วยรางวัลที่ Sarah ต้องเก็บเพื่อชนะเกม
    โหลดรูป gold_trophy.png และวาดพร้อม animation หมุน/กระเด้ง
    """

    def __init__(self, x: int, y: int, size: int = 32):
        super().__init__()
        self.size = size
        self.rect = pygame.Rect(x, y, size, size)
        self.collected = False

        # โหลดรูปถ้วยรางวัล
        try:
            img = pygame.image.load(
                "assets/items/gold_trophy.png"
            ).convert_alpha()
            self.image = pygame.transform.smoothscale(img, (size, size))
        except FileNotFoundError:
            # fallback: วาดดาวสีทอง
            self.image = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.polygon(
                self.image,
                (255, 215, 0),
                [
                    (size // 2, 2),
                    (size - 2, size - 2),
                    (2, size // 4),
                    (size - 2, size // 4),
                    (2, size - 2),
                ],
            )

        # animation: bob ขึ้นลง
        self._timer: float = 0.0
        self._bob_offset = 0.0   # pixel offset ขึ้น/ลง
        self._bob_speed = 0.05   # radians ต่อ ms (ปรับได้)

    def update(self, dt: int):
        """อัปเดต animation bob"""
        if self.collected:
            return
        import math
        self._timer += dt * self._bob_speed
        self._bob_offset = math.sin(self._timer) * 4  # ±4 pixels

    def draw(self, surface: pygame.Surface):
        """วาด Trophy บน surface"""
        if self.collected:
            return
        draw_y = self.rect.y + int(self._bob_offset)
        surface.blit(self.image, (self.rect.x, draw_y))

    def collides_with(self, rect: pygame.Rect) -> bool:
        """ตรวจสอบว่า rect ชนกับ Trophy หรือไม่"""
        if self.collected:
            return False
        return self.rect.colliderect(rect)
