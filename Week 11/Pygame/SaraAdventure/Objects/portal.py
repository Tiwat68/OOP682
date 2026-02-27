import pygame


# รหัส tile index ของ Portal ใน items layer
PORTAL_TILE_ID = 99


class Portal(pygame.sprite.Sprite):
    """
    Portal — ประตูพิเศษที่พาผู้เล่นไปยังแผนที่ถัดไป
    วาดเป็นวงรีเรืองแสงสีม่วง พร้อมแอนิเมชัน pulse
    """

    COLOR_OUTER = (160, 32, 240)   # ม่วงเข้ม
    COLOR_INNER = (210, 140, 255)  # ม่วงอ่อน
    COLOR_GLOW  = (100, 0, 180, 80)  # ม่วงโปร่ง (สำหรับ glow)

    def __init__(self, x: int, y: int, size: int = 32):
        super().__init__()
        self.size = size
        self.rect = pygame.Rect(x, y, size, size)
        self._timer = 0          # ตัวนับสำหรับ animation
        self._pulse = 0.0        # ค่า pulse  [0.0, 1.0]
        self._pulse_dir = 1      # ทิศทาง pulse (+/-)

    def update(self, dt: int):
        """อัปเดต animation pulse"""
        self._timer += dt
        speed = 0.003            # ความเร็ว pulse ต่อ ms
        self._pulse += speed * dt * self._pulse_dir
        if self._pulse >= 1.0:
            self._pulse = 1.0
            self._pulse_dir = -1
        elif self._pulse <= 0.0:
            self._pulse = 0.0
            self._pulse_dir = 1

    def draw(self, surface: pygame.Surface):
        """วาด Portal บน surface"""
        cx = self.rect.centerx
        cy = self.rect.centery
        r_outer = int(self.size // 2)
        r_inner = int(r_outer * (0.5 + 0.2 * self._pulse))

        # Glow layer (ใช้ surface โปร่งใส)
        glow_surf = pygame.Surface(
            (r_outer * 4, r_outer * 4), pygame.SRCALPHA
        )
        pygame.draw.ellipse(
            glow_surf, self.COLOR_GLOW,
            glow_surf.get_rect()
        )
        surface.blit(glow_surf, (cx - r_outer * 2, cy - r_outer * 2))

        # วงนอก
        pygame.draw.ellipse(
            surface, self.COLOR_OUTER,
            pygame.Rect(cx - r_outer, cy - r_outer, r_outer * 2, r_outer * 2)
        )
        # วงใน (pulse)
        pygame.draw.ellipse(
            surface, self.COLOR_INNER,
            pygame.Rect(cx - r_inner, cy - r_inner, r_inner * 2, r_inner * 2)
        )

    def collides_with(self, rect: pygame.Rect) -> bool:
        """ตรวจสอบว่า rect ชนกับ Portal หรือไม่"""
        return self.rect.colliderect(rect)
