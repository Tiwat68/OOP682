import pygame
import sys

from Chars.sara import Hero
from Maps.tile_map import TileMap, MapLayer
from Maps import forest_map as FM
from Maps import space_map as SM
from Objects.portal import Portal, PORTAL_TILE_ID
from Objects.trophy import Trophy, TROPHY_TILE_ID
from Objects.bullet import Bullet

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
TILE_SIZE   = 32
MAP_COLS    = 20
MAP_ROWS    = 20
SCREEN_W    = TILE_SIZE * MAP_COLS  # 640
SCREEN_H    = TILE_SIZE * MAP_ROWS  # 640
FPS         = 60

# Game states
STATE_FOREST = "forest"
STATE_SPACE  = "space"
STATE_WIN    = "win"


class SaraAdventure:
    """Game class หลัก — จัดการ state machine และ game loop"""

    def __init__(self):
        pygame.mixer.pre_init(0, 0, 0, 0)  # ปิด audio (ไม่มี audio device)
        pygame.init()

        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Sara's Adventure")

        self.clock  = pygame.time.Clock()
        # ใช้ฟอนต์ Sarabun (รองรับภาษาไทย)
        _font_path = "assets/Sarabun-Regular.ttf"
        self.font_s = pygame.font.Font(_font_path, 26)
        self.font_l = pygame.font.Font(_font_path, 58)

        # --- โหลดแผนที่ Forest (Map 1) ---
        self.forest_map = TileMap(
            tileset_path="assets/maps/forest_tileset.png",
            grass_layer=MapLayer(FM.GRASS_LAYER),
            path_layer =MapLayer(FM.PATH_LAYER),
            items_layer=MapLayer(FM.ITEMS_LAYER),
            tile_size=TILE_SIZE,
            cols_in_sheet=8,
            grass_rot_layer=MapLayer(FM.GRASS_ROT_LAYER),
        )

        # --- โหลดแผนที่ Space (Map 2) ---
        self.space_map = TileMap(
            tileset_path="assets/maps/space_tileset.png",
            grass_layer=MapLayer(SM.GRASS_LAYER),
            path_layer =MapLayer(SM.PATH_LAYER),
            items_layer=MapLayer(SM.ITEMS_LAYER),
            tile_size=TILE_SIZE,
            cols_in_sheet=8,
        )

        # --- สร้าง Portal จาก items layer ของ Forest Map ---
        self.portal = self._make_portal(self.forest_map)

        # --- สร้าง Trophy จาก items layer ของ Space Map ---
        self.trophy = self._make_trophy(self.space_map)

        # --- สร้างตัวละคร Sarah ---
        self.hero = Hero(
            name="Sara",
            filename="assets/sara/sara_spritesheet.png",
            x=FM.SARA_START_X,
            y=FM.SARA_START_Y,
            display_w=32,
            display_h=48,
        )

        # --- เริ่มต้น state ---
        self.state = STATE_FOREST

        # ตัวแปร win screen
        self._win_timer = 0
        self._stars = self._make_stars(60)

        # รายการกระสุน (Bullet)
        self.bullets: list[Bullet] = []

    # ------------------------------------------------------------------
    # Factory helpers
    # ------------------------------------------------------------------

    def _make_portal(self, tile_map: TileMap) -> Portal | None:
        """ค้นหา tile_id=PORTAL_TILE_ID ใน items layer แล้วสร้าง Portal"""
        for tile_id, rect in tile_map.get_items_rects():
            if tile_id == PORTAL_TILE_ID:
                return Portal(rect.x, rect.y, TILE_SIZE)
        return None

    def _make_trophy(self, tile_map: TileMap) -> Trophy | None:
        """ค้นหา tile_id=TROPHY_TILE_ID ใน items layer แล้วสร้าง Trophy"""
        for tile_id, rect in tile_map.get_items_rects():
            if tile_id == TROPHY_TILE_ID:
                return Trophy(rect.x, rect.y, TILE_SIZE)
        return None

    def _make_stars(self, n: int) -> list[tuple[int, int, int]]:
        """สร้างดาวสำหรับ win screen (x, y, radius)"""
        import random
        rng = random.Random(42)
        return [
            (rng.randint(0, SCREEN_W), rng.randint(0, SCREEN_H), rng.randint(1, 3))
            for _ in range(n)
        ]

    # ------------------------------------------------------------------
    # Event handling
    # ------------------------------------------------------------------

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                # Space = ยิงกระสุนดิน
                if event.key == pygame.K_SPACE and self.state != STATE_WIN:
                    cx = self.hero.rect.centerx
                    cy = self.hero.rect.centery
                    self.bullets.append(Bullet(cx, cy, self.hero.row))

    # ------------------------------------------------------------------
    # Update logic per state
    # ------------------------------------------------------------------

    def _update_forest(self, dt: int):
        self.hero.handle_input()
        self.hero.update(dt)
        self._update_bullets()
        if self.portal:
            self.portal.update(dt)
            if self.portal.collides_with(self.hero.rect):
                self._enter_space()

    def _update_space(self, dt: int):
        self.hero.handle_input()
        self.hero.update(dt)
        self._update_bullets()
        if self.trophy:
            self.trophy.update(dt)
            if self.trophy.collides_with(self.hero.rect):
                self.trophy.collected = True
                self.state = STATE_WIN

    def _enter_space(self):
        """เปลี่ยน state ไป Space Map"""
        self.state = STATE_SPACE
        self.hero.rect.x = SM.SARA_START_X
        self.hero.rect.y = SM.SARA_START_Y
        self.bullets.clear()    # ล้างกระสุนเมื่อเปลี่ยนแผนที่

    def _update_bullets(self):
        """อัปเดตกระสุนทุกตัว และลบตัวที่ออกนอกจอ"""
        for b in self.bullets:
            b.update(SCREEN_W, SCREEN_H)
        self.bullets = [b for b in self.bullets if b.alive]

    # ------------------------------------------------------------------
    # Draw methods
    # ------------------------------------------------------------------

    def _draw_forest(self):
        self.forest_map.draw(self.screen)
        if self.portal:
            self.portal.draw(self.screen)
        for b in self.bullets:
            b.draw(self.screen)
        self.hero.draw(self.screen)
        label = self.font_s.render("Map 1: ป่า — หา Portal สีม่วง!", True, (255, 255, 255))
        self.screen.blit(label, (8, 8))

    def _draw_space(self):
        self.space_map.draw(self.screen)
        if self.trophy:
            self.trophy.draw(self.screen)
        for b in self.bullets:
            b.draw(self.screen)
        self.hero.draw(self.screen)
        label = self.font_s.render("Map 2: อวกาศ — เก็บถ้วยรางวัล!", True, (255, 255, 200))
        self.screen.blit(label, (8, 8))

    def _draw_win(self):
        """หน้าจอแสดงความยินดี"""
        self._win_timer += 1

        # พื้นหลังไล่สี
        self.screen.fill((10, 5, 30))

        # วาดดาว
        for (sx, sy, sr) in self._stars:
            bright = 150 + int(50 * abs(pygame.time.get_ticks() % 2000 / 1000 - 1))
            pygame.draw.circle(self.screen, (bright, bright, bright), (sx, sy), sr)

        # วัตถุประสงค์หลัก
        title = self.font_l.render("🏆 You win! 🏆", True, (255, 215, 0))
        sub   = self.font_s.render("Sarah Adventure!", True, (255, 255, 200))
        hint  = self.font_s.render("Press ESC to quit", True, (180, 180, 180))

        self.screen.blit(title, title.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 - 60)))
        self.screen.blit(sub,   sub.get_rect  (center=(SCREEN_W // 2, SCREEN_H // 2 + 10)))
        self.screen.blit(hint,  hint.get_rect (center=(SCREEN_W // 2, SCREEN_H // 2 + 60)))

        # วาดดาวตกประดับ
        import math
        for i in range(8):
            angle = (pygame.time.get_ticks() / 800 + i * math.pi / 4)
            rx = int(SCREEN_W // 2 + 160 * math.cos(angle))
            ry = int(SCREEN_H // 2 + 100 * math.sin(angle))
            pygame.draw.circle(self.screen, (255, 200, 0), (rx, ry), 6)
            pygame.draw.circle(self.screen, (255, 255, 255), (rx, ry), 3)

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------

    def start(self):
        while True:
            dt = self.clock.tick(FPS)
            self._handle_events()

            # --- Update ---
            if self.state == STATE_FOREST:
                self._update_forest(dt)
            elif self.state == STATE_SPACE:
                self._update_space(dt)
            # STATE_WIN: ไม่มี update พิเศษ

            # --- Draw ---
            self.screen.fill((0, 0, 0))

            if self.state == STATE_FOREST:
                self._draw_forest()
            elif self.state == STATE_SPACE:
                self._draw_space()
            elif self.state == STATE_WIN:
                self._draw_win()

            pygame.display.flip()


if __name__ == "__main__":
    game = SaraAdventure()
    game.start()