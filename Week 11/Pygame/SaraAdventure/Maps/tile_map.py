import pygame


# ขนาด tile ที่แสดงผลบนหน้าจอ (pixels)
TILE_SIZE = 32


class MapLayer:
    """
    เก็บข้อมูล tile index ของ 1 layer ในแผนที่ (grid 2D)

    tile_data: list ของ list  เช่น [[1,2,0,...], [0,1,3,...], ...]
       0  = ไม่มี tile / โปร่งใส (ไม่วาด)
       >0 = tile index ใน tileset (เริ่มนับที่ 1)
    """

    def __init__(self, tile_data: list[list[int]]):
        self.tile_data = tile_data
        self.rows = len(tile_data)
        self.cols = len(tile_data[0]) if tile_data else 0

    def get_tile(self, row: int, col: int) -> int:
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.tile_data[row][col]
        return 0


class TileMap:
    """
    จัดการแผนที่แบบ Multi-Layer (grass -> path -> items)

    tileset_path   : path ไปยังไฟล์ PNG ของ tileset
    tile_size      : ขนาด tile บนหน้าจอ (display size) -- default 32px
    cols_in_sheet  : จำนวนคอลัมน์ใน tileset PNG
    rows_in_sheet  : จำนวนแถวใน tileset PNG
    """

    LAYER_GRASS = 0
    LAYER_PATH  = 1
    LAYER_ITEMS = 2

    def __init__(
        self,
        tileset_path: str,
        grass_layer: MapLayer,
        path_layer: MapLayer,
        items_layer: MapLayer,
        tile_size: int = TILE_SIZE,
        cols_in_sheet: int = 8,
        rows_in_sheet: int = 8,
        grass_rot_layer: MapLayer | None = None,
    ):
        self.tile_size      = tile_size
        self.cols_in_sheet  = cols_in_sheet
        self.layers: list[MapLayer] = [grass_layer, path_layer, items_layer]
        self.grass_rot_layer = grass_rot_layer  # optional rotation layer

        # โหลด tileset
        self.tileset = pygame.image.load(tileset_path).convert_alpha()
        sheet_w, sheet_h = self.tileset.get_size()

        # ขนาดเฟรมจริงในชีต
        self.sheet_tile_w = sheet_w // cols_in_sheet
        self.sheet_tile_h = sheet_h // rows_in_sheet

        # คำนวณขนาดแผนที่ (pixels บนหน้าจอ)
        self.map_cols     = grass_layer.cols
        self.map_rows     = grass_layer.rows
        self.pixel_width  = self.map_cols * tile_size
        self.pixel_height = self.map_rows * tile_size

        # Cache for rotated tile surfaces
        self._rot_cache: dict[tuple, pygame.Surface] = {}

        # Pre-render แผนที่ลง surface
        self._surface = pygame.Surface(
            (self.pixel_width, self.pixel_height), pygame.SRCALPHA
        )
        self._render()

    # ------------------------------------------------------------------

    def _get_tile_surface(self, tile_index: int, rotation: int = 0) -> pygame.Surface:
        """
        ดึง tile จาก sheet ตาม tile_index (1-based)
        scale ลงเป็น tile_size x tile_size แล้ว rotate ตาม rotation (0/90/180/270)
        ผลลัพธ์ถูก cache ตาม (tile_index, rotation)
        """
        cache_key = (tile_index, rotation)
        if cache_key in self._rot_cache:
            return self._rot_cache[cache_key]

        idx = tile_index - 1
        sheet_col = idx % self.cols_in_sheet
        sheet_row = idx // self.cols_in_sheet
        x = sheet_col * self.sheet_tile_w
        y = sheet_row * self.sheet_tile_h

        sheet_w, sheet_h = self.tileset.get_size()
        if (x + self.sheet_tile_w > sheet_w or
                y + self.sheet_tile_h > sheet_h):
            x, y = 0, 0

        raw = self.tileset.subsurface(
            pygame.Rect(x, y, self.sheet_tile_w, self.sheet_tile_h)
        )
        scaled = pygame.transform.smoothscale(raw, (self.tile_size, self.tile_size))
        if rotation:
            scaled = pygame.transform.rotate(scaled, -rotation)  # -deg = CW

        self._rot_cache[cache_key] = scaled
        return scaled

    def _render(self):
        """วาด grass + path layer ลง internal surface"""
        self._surface.fill((0, 0, 0, 0))

        # --- Grass layer (with optional rotation) ---
        grass = self.layers[self.LAYER_GRASS]
        for row in range(grass.rows):
            for col in range(grass.cols):
                tile_idx = grass.get_tile(row, col)
                if tile_idx == 0:
                    continue
                rotation = (
                    self.grass_rot_layer.get_tile(row, col)
                    if self.grass_rot_layer else 0
                )
                tile_surf = self._get_tile_surface(tile_idx, rotation)
                self._surface.blit(
                    tile_surf,
                    (col * self.tile_size, row * self.tile_size)
                )

        # --- Path layer (no rotation support needed) ---
        path = self.layers[self.LAYER_PATH]
        for row in range(path.rows):
            for col in range(path.cols):
                tile_idx = path.get_tile(row, col)
                if tile_idx == 0:
                    continue
                tile_surf = self._get_tile_surface(tile_idx)
                self._surface.blit(
                    tile_surf,
                    (col * self.tile_size, row * self.tile_size)
                )

    # ------------------------------------------------------------------

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        surface.blit(self._surface, (offset_x, offset_y))

    def get_items_rects(self) -> list[tuple[int, pygame.Rect]]:
        result = []
        items_layer = self.layers[self.LAYER_ITEMS]
        for row in range(items_layer.rows):
            for col in range(items_layer.cols):
                tile_idx = items_layer.get_tile(row, col)
                if tile_idx != 0:
                    rect = pygame.Rect(
                        col * self.tile_size,
                        row * self.tile_size,
                        self.tile_size,
                        self.tile_size,
                    )
                    result.append((tile_idx, rect))
        return result
