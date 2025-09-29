"""
Sample tile generator for testing
Creates placeholder map tiles for the Bay Area
"""

import os
from PIL import Image, ImageDraw, ImageFont
import math

def create_sample_tiles():
    """Create sample map tiles for Bay Area (zoom levels 10-14)"""
    base_dir = "maps/bay_area_tiles"
    
    # San Francisco Bay Area bounds (approximate)
    # Zoom level 12: covers roughly SF Bay Area
    center_lat = 37.7749
    center_lon = -122.4194
    
    for zoom in range(10, 15):  # Zoom levels 10-14
        zoom_dir = os.path.join(base_dir, str(zoom))
        os.makedirs(zoom_dir, exist_ok=True)
        
        # Calculate tile bounds for this zoom level
        n = 2 ** zoom
        
        # Convert center to tile coordinates
        center_tile_x = int((center_lon + 180.0) / 360.0 * n)
        center_tile_y = int((1.0 - math.asinh(math.tan(math.radians(center_lat))) / math.pi) / 2.0 * n)
        
        # Create tiles around center (5x5 grid)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                tile_x = center_tile_x + dx
                tile_y = center_tile_y + dy
                
                # Create tile directory
                tile_dir = os.path.join(zoom_dir, str(tile_x))
                os.makedirs(tile_dir, exist_ok=True)
                
                # Generate tile image
                tile_path = os.path.join(tile_dir, f"{tile_y}.png")
                create_tile_image(tile_path, tile_x, tile_y, zoom)

def create_tile_image(file_path: str, tile_x: int, tile_y: int, zoom: int):
    """Create a sample tile image"""
    size = 256
    
    # Create base color based on tile position
    base_color = (
        (tile_x * 50) % 255,
        (tile_y * 50) % 255,
        ((tile_x + tile_y) * 30) % 255
    )
    
    # Create image
    img = Image.new('RGB', (size, size), base_color)
    draw = ImageDraw.Draw(img)
    
    # Draw grid lines
    grid_color = (255, 255, 255, 128)
    for i in range(0, size, 32):
        draw.line([(i, 0), (i, size)], fill=grid_color, width=1)
        draw.line([(0, i), (size, i)], fill=grid_color, width=1)
    
    # Draw tile coordinates
    try:
        font = ImageFont.load_default()
    except:
        font = None
    
    text = f"{zoom}/{tile_x}/{tile_y}"
    if font:
        draw.text((10, 10), text, fill=(255, 255, 255), font=font)
    else:
        draw.text((10, 10), text, fill=(255, 255, 255))
    
    # Add some "geographic" features
    # Draw some "roads"
    road_color = (100, 100, 100)
    draw.line([(0, size//2), (size, size//2)], fill=road_color, width=3)
    draw.line([(size//2, 0), (size//2, size)], fill=road_color, width=3)
    
    # Draw some "water" if this might be SF Bay
    if tile_x % 3 == 0:  # Simulate water tiles
        water_color = (70, 130, 180)
        draw.ellipse([50, 50, 200, 200], fill=water_color)
    
    # Save image
    img.save(file_path, "PNG")

if __name__ == "__main__":
    print("Creating sample map tiles...")
    create_sample_tiles()
    print("Sample tiles created in maps/bay_area_tiles/")
