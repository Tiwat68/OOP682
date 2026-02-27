# -*- coding: utf-8 -*-
"""
map_editor.py  --  Map Editor for SaraAdventure
=================================================
Map size   : 20 x 20
Tileset    : assets/maps/forest_tileset.png  (8x8 grid = 64 tiles)
Tile index : 1-based  (1 = row0,col0 = grass)

Controls
--------
  Left-click  on Map       : Paint selected tile
  Right-click on Map       : Cycle tile index +1
  Left-drag   on Map       : Paint continuously
  Left-click  on Panel     : Select tile from tileset
  [  (or Q)               : Rotate current cell / selected 90 deg CCW
  ]  (or E)               : Rotate current cell / selected 90 deg CW
  S                        : Save map to Maps/forest_map.py
  R                        : Reset all cells to tile 1, rotation 0
  ESC                      : Quit
"""

import pygame
import sys
import os
import re

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
TILE_SIZE    = 32
MAP_COLS     = 20
MAP_ROWS     = 20
MAP_W        = TILE_SIZE * MAP_COLS   # 640
MAP_H        = TILE_SIZE * MAP_ROWS   # 640

SHEET_COLS   = 8
SHEET_ROWS   = 8
TOTAL_TILES  = SHEET_COLS * SHEET_ROWS  # 64

PANEL_TILE   = 48
PANEL_COLS   = SHEET_COLS
PANEL_W      = PANEL_COLS * PANEL_TILE   # 384
PANEL_PAD    = 10

SCREEN_W     = MAP_W + PANEL_W + PANEL_PAD * 2
SCREEN_H     = MAP_H

FPS          = 60

BG_COLOR     = (30, 30, 30)
GRID_COLOR   = (60, 60, 60)
SEL_BORDER   = (255, 220, 0)
PANEL_BG     = (20, 20, 20)

TILESET_PATH  = "assets/maps/forest_tileset.png"
FOREST_MAP_PY = "Maps/forest_map.py"

ROTATIONS = [0, 90, 180, 270]   # allowed rotation values

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_tileset(path, sheet_cols, sheet_rows):
    sheet = pygame.image.load(path).convert_alpha()
    sw, sh = sheet.get_size()
    tw, th = sw // sheet_cols, sh // sheet_rows
    tiles = []
    for r in range(sheet_rows):
        for c in range(sheet_cols):
            tiles.append(sheet.subsurface(pygame.Rect(c * tw, r * th, tw, th)))
    return tiles, tw, th


def make_grid(rows, cols, default_tile=1, default_rot=0):
    """Each cell: [tile_idx (1-based), rotation (0/90/180/270)]"""
    return [[[default_tile, default_rot] for _ in range(cols)] for _ in range(rows)]


def _fmt_row(row_data, key):
    """Format a single row as integer list string."""
    return "[" + ", ".join(f"{cell[key]:3d}" for cell in row_data) + "]"


def save_to_forest_map(grid):
    """Overwrite GRASS_LAYER and GRASS_ROT_LAYER in Maps/forest_map.py."""
    if not os.path.exists(FOREST_MAP_PY):
        print(f"[ERROR] {FOREST_MAP_PY} not found!")
        return False

    with open(FOREST_MAP_PY, "r", encoding="utf-8") as f:
        content = f.read()

    # Build new layer strings
    def build_layer(key, name):
        lines = [f"{name} = ["]
        for row in grid:
            lines.append("    " + _fmt_row(row, key) + ",")
        lines.append("]")
        return "\n".join(lines)

    new_grass = build_layer(0, "GRASS_LAYER")
    new_rot   = build_layer(1, "GRASS_ROT_LAYER")

    # Replace GRASS_LAYER block
    pattern_grass = r"GRASS_LAYER\s*=\s*\[.*?\n\]"
    if re.search(pattern_grass, content, re.DOTALL):
        content = re.sub(pattern_grass, new_grass, content, flags=re.DOTALL)
    else:
        content += "\n\n" + new_grass

    # Replace or append GRASS_ROT_LAYER block
    pattern_rot = r"GRASS_ROT_LAYER\s*=\s*\[.*?\n\]"
    if re.search(pattern_rot, content, re.DOTALL):
        content = re.sub(pattern_rot, new_rot, content, flags=re.DOTALL)
    else:
        content += "\n\n" + new_rot

    with open(FOREST_MAP_PY, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"[OK] Saved to {FOREST_MAP_PY}")
    return True


# ---------------------------------------------------------------------------
# MapEditor
# ---------------------------------------------------------------------------

class MapEditor:
    def __init__(self):
        pygame.mixer.pre_init(0, 0, 0, 0)
        pygame.init()

        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption(
            "Map Editor | LClick=Paint  RClick=+Tile  [ ]=Rotate  S=Save  R=Reset  ESC=Quit"
        )
        self.clock    = pygame.time.Clock()
        self.font     = pygame.font.SysFont(None, 18)
        self.font_med = pygame.font.SysFont(None, 22)

        # Load tileset
        self.raw_tiles, self.tw, self.th = load_tileset(
            TILESET_PATH, SHEET_COLS, SHEET_ROWS
        )
        self.map_tiles   = [pygame.transform.smoothscale(t, (TILE_SIZE, TILE_SIZE)) for t in self.raw_tiles]
        self.panel_tiles = [pygame.transform.smoothscale(t, (PANEL_TILE,  PANEL_TILE))  for t in self.raw_tiles]

        # Grid: each cell = [tile_idx, rotation]
        self.grid = make_grid(MAP_ROWS, MAP_COLS)

        # Current brush
        self.selected_tile = 1
        self.selected_rot  = 0   # 0 / 90 / 180 / 270

        # Hover surface
        self.hover_surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        self.hover_surf.fill((255, 255, 0, 55))

        self.panel_x = MAP_W + PANEL_PAD

        # Rotation cache: (tile_idx, rotation) -> Surface (32x32)
        self._rot_cache: dict[tuple, pygame.Surface] = {}

    # ------------------------------------------------------------------
    # Tile rendering with rotation
    # ------------------------------------------------------------------

    def _get_tile_surf(self, tile_idx, rotation):
        key = (tile_idx, rotation)
        if key not in self._rot_cache:
            base = self.map_tiles[tile_idx - 1]
            rotated = pygame.transform.rotate(base, -rotation)  # pygame rotates CCW, so negate for CW
            self._rot_cache[key] = rotated
        return self._rot_cache[key]

    # ------------------------------------------------------------------
    # Mouse → grid / panel position
    # ------------------------------------------------------------------

    def _grid_pos(self, mx, my):
        if 0 <= mx < MAP_W and 0 <= my < MAP_H:
            return my // TILE_SIZE, mx // TILE_SIZE
        return None

    def _panel_idx(self, mx, my):
        px = mx - self.panel_x
        py = my - 30
        if 0 <= px < PANEL_W and 0 <= py:
            col = px // PANEL_TILE
            row = py // PANEL_TILE
            if col < PANEL_COLS:
                idx = row * PANEL_COLS + col + 1
                if 1 <= idx <= TOTAL_TILES:
                    return idx
        return None

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._quit()

                elif event.key == pygame.K_s:
                    ok = save_to_forest_map(self.grid)
                    msg = "Saved to Maps/forest_map.py!" if ok else "Save failed (check console)"
                    pygame.display.set_caption(f"Map Editor | {msg}")

                elif event.key == pygame.K_r:
                    self.grid = make_grid(MAP_ROWS, MAP_COLS)
                    self.selected_rot = 0

                # Rotate BRUSH: [ or Q = -90 (CCW), ] or E = +90 (CW)
                elif event.key in (pygame.K_LEFTBRACKET,  pygame.K_q):
                    self.selected_rot = (self.selected_rot - 90) % 360

                elif event.key in (pygame.K_RIGHTBRACKET, pygame.K_e):
                    self.selected_rot = (self.selected_rot + 90) % 360

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                # Panel click → select tile
                pidx = self._panel_idx(mx, my)
                if pidx is not None:
                    self.selected_tile = pidx
                    continue

                # Map click
                pos = self._grid_pos(mx, my)
                if pos:
                    r, c = pos
                    if event.button == 1:   # left → paint brush
                        self.grid[r][c][0] = self.selected_tile
                        self.grid[r][c][1] = self.selected_rot
                    elif event.button == 3: # right → cycle tile +1
                        self.grid[r][c][0] = self.grid[r][c][0] % TOTAL_TILES + 1

            elif event.type == pygame.MOUSEMOTION:
                if pygame.mouse.get_pressed()[0]:   # left-drag → paint
                    mx, my = event.pos
                    pos = self._grid_pos(mx, my)
                    if pos:
                        r, c = pos
                        self.grid[r][c][0] = self.selected_tile
                        self.grid[r][c][1] = self.selected_rot

    # ------------------------------------------------------------------
    # Draw
    # ------------------------------------------------------------------

    def draw_map(self):
        mx, my = pygame.mouse.get_pos()
        hover = self._grid_pos(mx, my)

        for row in range(MAP_ROWS):
            for col in range(MAP_COLS):
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                cell = self.grid[row][col]
                surf = self._get_tile_surf(cell[0], cell[1])
                self.screen.blit(surf, (x, y))

        # Grid lines
        for col in range(MAP_COLS + 1):
            pygame.draw.line(self.screen, GRID_COLOR, (col*TILE_SIZE, 0), (col*TILE_SIZE, MAP_H))
        for row in range(MAP_ROWS + 1):
            pygame.draw.line(self.screen, GRID_COLOR, (0, row*TILE_SIZE), (MAP_W, row*TILE_SIZE))

        # Hover
        if hover:
            hr, hc = hover
            self.screen.blit(self.hover_surf, (hc*TILE_SIZE, hr*TILE_SIZE))
            cell = self.grid[hr][hc]
            info = f"[{hr},{hc}]  tile={cell[0]}  rot={cell[1]}"
            lbl = self.font.render(info, True, (255, 255, 0))
            pygame.draw.rect(self.screen, (0,0,0), pygame.Rect(0, MAP_H-20, 300, 20))
            self.screen.blit(lbl, (4, MAP_H-18))

    def draw_panel(self):
        pygame.draw.rect(self.screen, PANEL_BG,
                         pygame.Rect(MAP_W, 0, PANEL_W + PANEL_PAD*2, SCREEN_H))

        # Header
        hdr = self.font_med.render("Tileset — click to select", True, (200, 200, 200))
        self.screen.blit(hdr, (self.panel_x, 6))

        # Tile grid
        for i, surf in enumerate(self.panel_tiles):
            col = i % PANEL_COLS
            row = i // PANEL_COLS
            x = self.panel_x + col * PANEL_TILE
            y = 30      + row * PANEL_TILE
            self.screen.blit(surf, (x, y))
            pygame.draw.rect(self.screen, (50, 50, 50), pygame.Rect(x, y, PANEL_TILE, PANEL_TILE), 1)
            if i + 1 == self.selected_tile:
                pygame.draw.rect(self.screen, SEL_BORDER, pygame.Rect(x, y, PANEL_TILE, PANEL_TILE), 3)
            num = self.font.render(str(i+1), True, (200, 200, 200))
            self.screen.blit(num, (x+2, y+PANEL_TILE-16))

        # Preview + rotation indicator
        panel_rows = (TOTAL_TILES + PANEL_COLS - 1) // PANEL_COLS
        py = 30 + panel_rows * PANEL_TILE + 12

        if py + 80 < SCREEN_H:
            # Draw rotated preview (64x64)
            base = pygame.transform.smoothscale(self.raw_tiles[self.selected_tile - 1], (64, 64))
            preview = pygame.transform.rotate(base, -self.selected_rot)
            self.screen.blit(preview, (self.panel_x, py))

            sel_info = self.font_med.render(
                f"Tile {self.selected_tile}  Rot {self.selected_rot}",
                True, (255, 220, 80)
            )
            self.screen.blit(sel_info, (self.panel_x + 70, py + 8))

            # Draw 4 rotation buttons
            btn_y = py + 34
            for deg in ROTATIONS:
                btn_surf = self._make_rot_btn(self.selected_tile, deg, active=(deg == self.selected_rot))
                bx = self.panel_x + 70 + ROTATIONS.index(deg) * 54
                self.screen.blit(btn_surf, (bx, btn_y))
                lbl = self.font.render(f"{deg}", True, (200,200,200))
                self.screen.blit(lbl, (bx + 8, btn_y + 38))

        # Hints
        hints = [
            "LClick : paint tile",
            "RClick : tile +1",
            "Drag   : paint drag",
            "[ / Q  : rotate -90",
            "] / E  : rotate +90",
            "S      : Save to file",
            "R      : Reset all",
            "ESC    : Quit",
        ]
        hy = SCREEN_H - len(hints) * 17 - 6
        for h in hints:
            s = self.font.render(h, True, (130, 130, 130))
            self.screen.blit(s, (self.panel_x, hy))
            hy += 17

    def _make_rot_btn(self, tile_idx, deg, active=False):
        """Create a small 48x52 button showing the tile rotated by deg."""
        btn = pygame.Surface((48, 52), pygame.SRCALPHA)
        color = (80, 80, 30) if active else (40, 40, 40)
        btn.fill(color)
        icon = pygame.transform.smoothscale(self.raw_tiles[tile_idx - 1], (44, 44))
        icon = pygame.transform.rotate(icon, -deg)
        icon = pygame.transform.smoothscale(icon, (36, 36))
        btn.blit(icon, (6, 2))
        border_col = (255, 200, 0) if active else (80, 80, 80)
        pygame.draw.rect(btn, border_col, pygame.Rect(0, 0, 48, 52), 2)
        return btn

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------

    def run(self):
        while True:
            self.clock.tick(FPS)
            self.handle_events()
            self.screen.fill(BG_COLOR)
            self.draw_map()
            self.draw_panel()
            pygame.display.flip()

    def _quit(self):
        pygame.quit()
        sys.exit()


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    editor = MapEditor()
    editor.run()
