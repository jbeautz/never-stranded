"""
Map Renderer Module
Handles loading and rendering of offline map tiles
"""

import os
import math
import pygame
from PIL import Image
from typing import Tuple, List, Optional
import config

class TileCoordinate:
    """Container for tile coordinates"""
    def __init__(self, x: int, y: int, z: int):
        self.x = x
        self.y = y
        self.z = z
    
    def __str__(self):
        return f"Tile({self.x}, {self.y}, {self.z})"

class MapRenderer:
    """Handles map tile loading and rendering"""
    
    def __init__(self, tile_cache_dir: str = config.TILE_CACHE_DIR):
        self.tile_cache_dir = tile_cache_dir
        self.tile_cache = {}  # Cache loaded tiles in memory
        self.current_zoom = config.DEFAULT_ZOOM_LEVEL
        self.center_lat = config.DEFAULT_CENTER_LAT
        self.center_lon = config.DEFAULT_CENTER_LON
        
        # Ensure tile cache directory exists
        os.makedirs(tile_cache_dir, exist_ok=True)
        
    def lat_lon_to_tile(self, lat: float, lon: float, zoom: int) -> TileCoordinate:
        """Convert latitude/longitude to tile coordinates"""
        lat_rad = math.radians(lat)
        n = 2.0 ** zoom
        
        x = int((lon + 180.0) / 360.0 * n)
        y = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
        
        return TileCoordinate(x, y, zoom)
    
    def tile_to_lat_lon(self, tile: TileCoordinate) -> Tuple[float, float]:
        """Convert tile coordinates to latitude/longitude"""
        n = 2.0 ** tile.z
        
        lon = tile.x / n * 360.0 - 180.0
        lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * tile.y / n)))
        lat = math.degrees(lat_rad)
        
        return lat, lon
    
    def get_tile_path(self, tile: TileCoordinate) -> str:
        """Get file path for a tile"""
        return os.path.join(self.tile_cache_dir, str(tile.z), str(tile.x), f"{tile.y}.png")
    
    def load_tile(self, tile: TileCoordinate) -> Optional[pygame.Surface]:
        """Load a tile image from cache or disk"""
        tile_key = f"{tile.z}_{tile.x}_{tile.y}"
        
        # Check memory cache first
        if tile_key in self.tile_cache:
            return self.tile_cache[tile_key]
        
        # Try to load from disk
        tile_path = self.get_tile_path(tile)
        if os.path.exists(tile_path):
            try:
                # Load with PIL first, then convert to pygame surface
                pil_image = Image.open(tile_path)
                mode = pil_image.mode
                size = pil_image.size
                data = pil_image.tobytes()
                
                # Convert to pygame surface
                pygame_surface = pygame.image.fromstring(data, size, mode)
                
                # Cache in memory
                self.tile_cache[tile_key] = pygame_surface
                return pygame_surface
                
            except Exception as e:
                print(f"Error loading tile {tile}: {e}")
        
        # Return a placeholder tile if not found
        return self._create_placeholder_tile()
    
    def _create_placeholder_tile(self) -> pygame.Surface:
        """Create a placeholder tile when map data is missing"""
        surface = pygame.Surface((config.TILE_SIZE, config.TILE_SIZE))
        surface.fill((200, 200, 200))  # Light gray
        
        # Draw a simple grid pattern
        pygame.draw.line(surface, (150, 150, 150), (0, 0), (config.TILE_SIZE, 0), 1)
        pygame.draw.line(surface, (150, 150, 150), (0, 0), (0, config.TILE_SIZE), 1)
        
        # Add "No Data" text
        font = pygame.font.Font(None, 24)
        text = font.render("No Data", True, (100, 100, 100))
        text_rect = text.get_rect(center=(config.TILE_SIZE//2, config.TILE_SIZE//2))
        surface.blit(text, text_rect)
        
        return surface
    
    def get_visible_tiles(self, center_lat: float, center_lon: float, 
                         zoom: int, screen_width: int, screen_height: int) -> List[TileCoordinate]:
        """Get list of tiles visible on screen"""
        # Calculate center tile
        center_tile = self.lat_lon_to_tile(center_lat, center_lon, zoom)
        
        # Calculate how many tiles we need in each direction
        tiles_x = math.ceil(screen_width / config.TILE_SIZE) + 1
        tiles_y = math.ceil(screen_height / config.TILE_SIZE) + 1
        
        visible_tiles = []
        
        # Get tiles around center
        for dx in range(-tiles_x//2, tiles_x//2 + 1):
            for dy in range(-tiles_y//2, tiles_y//2 + 1):
                tile_x = center_tile.x + dx
                tile_y = center_tile.y + dy
                
                # Ensure tile coordinates are valid
                max_tile = 2 ** zoom
                if 0 <= tile_x < max_tile and 0 <= tile_y < max_tile:
                    visible_tiles.append(TileCoordinate(tile_x, tile_y, zoom))
        
        return visible_tiles
    
    def map_to_screen(self, lat: float, lon: float, 
                     center_lat: float, center_lon: float, zoom: int,
                     screen_width: int, screen_height: int) -> Tuple[int, int]:
        """Convert GPS coordinates to screen pixel coordinates"""
        # Convert both points to tile coordinates (with fractional parts)
        target_tile_x = (lon + 180.0) / 360.0 * (2 ** zoom)
        target_tile_y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * (2 ** zoom)
        
        center_tile_x = (center_lon + 180.0) / 360.0 * (2 ** zoom)
        center_tile_y = (1.0 - math.asinh(math.tan(math.radians(center_lat))) / math.pi) / 2.0 * (2 ** zoom)
        
        # Calculate pixel difference
        pixel_x = (target_tile_x - center_tile_x) * config.TILE_SIZE
        pixel_y = (target_tile_y - center_tile_y) * config.TILE_SIZE
        
        # Convert to screen coordinates (center of screen is origin)
        screen_x = int(screen_width // 2 + pixel_x)
        screen_y = int(screen_height // 2 + pixel_y)
        
        return screen_x, screen_y
    
    def screen_to_map(self, screen_x: int, screen_y: int,
                     center_lat: float, center_lon: float, zoom: int,
                     screen_width: int, screen_height: int) -> Tuple[float, float]:
        """Convert screen pixel coordinates to GPS coordinates"""
        # Convert screen coordinates to pixel offset from center
        pixel_x = screen_x - screen_width // 2
        pixel_y = screen_y - screen_height // 2
        
        # Convert center to tile coordinates
        center_tile_x = (center_lon + 180.0) / 360.0 * (2 ** zoom)
        center_tile_y = (1.0 - math.asinh(math.tan(math.radians(center_lat))) / math.pi) / 2.0 * (2 ** zoom)
        
        # Add pixel offset in tile space
        target_tile_x = center_tile_x + pixel_x / config.TILE_SIZE
        target_tile_y = center_tile_y + pixel_y / config.TILE_SIZE
        
        # Convert back to lat/lon
        n = 2.0 ** zoom
        lon = target_tile_x / n * 360.0 - 180.0
        lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * target_tile_y / n)))
        lat = math.degrees(lat_rad)
        
        return lat, lon
    
    def draw_map(self, surface: pygame.Surface, center_lat: float, center_lon: float, zoom: int):
        """Render map tiles on the given surface"""
        screen_width, screen_height = surface.get_size()
        
        # Get visible tiles
        visible_tiles = self.get_visible_tiles(center_lat, center_lon, zoom, 
                                             screen_width, screen_height)
        
        # Calculate offset for smooth scrolling
        center_tile = self.lat_lon_to_tile(center_lat, center_lon, zoom)
        center_tile_lat, center_tile_lon = self.tile_to_lat_lon(center_tile)
        
        # Get pixel offset of center point within its tile
        center_screen_x, center_screen_y = self.map_to_screen(
            center_lat, center_lon, center_tile_lat, center_tile_lon, 
            zoom, config.TILE_SIZE, config.TILE_SIZE
        )
        
        # Calculate base offset for tile positioning
        base_offset_x = screen_width // 2 - center_screen_x
        base_offset_y = screen_height // 2 - center_screen_y
        
        # Clear background
        surface.fill(config.BACKGROUND_COLOR)
        
        # Draw each visible tile
        for tile in visible_tiles:
            tile_surface = self.load_tile(tile)
            if tile_surface:
                # Calculate tile position on screen
                tile_screen_x = base_offset_x + (tile.x - center_tile.x) * config.TILE_SIZE
                tile_screen_y = base_offset_y + (tile.y - center_tile.y) * config.TILE_SIZE
                
                surface.blit(tile_surface, (tile_screen_x, tile_screen_y))
    
    def draw_position_marker(self, surface: pygame.Surface, lat: float, lon: float,
                           center_lat: float, center_lon: float, zoom: int):
        """Draw GPS position marker on the map"""
        screen_width, screen_height = surface.get_size()
        marker_x, marker_y = self.map_to_screen(lat, lon, center_lat, center_lon, zoom,
                                               screen_width, screen_height)
        
        # Only draw if marker is visible on screen
        if (0 <= marker_x <= screen_width and 0 <= marker_y <= screen_height):
            # Draw outer circle (white border)
            pygame.draw.circle(surface, (255, 255, 255), 
                             (marker_x, marker_y), config.POSITION_MARKER_SIZE + 2)
            # Draw inner circle (red center)
            pygame.draw.circle(surface, config.GPS_MARKER_COLOR, 
                             (marker_x, marker_y), config.POSITION_MARKER_SIZE)

# Convenience function for main application
def draw_map(surface: pygame.Surface, center_lat: float, center_lon: float, zoom: int = None):
    """Draw map centered on given coordinates"""
    if zoom is None:
        zoom = config.DEFAULT_ZOOM_LEVEL
    
    # This would typically use a global renderer instance
    # For now, create a temporary one
    renderer = MapRenderer()
    renderer.draw_map(surface, center_lat, center_lon, zoom)
