"""
Display Driver Module
Handles screen initialization and rendering
"""

import pygame
import sys
from typing import Tuple, Optional
import config

class DisplayDriver:
    """Manages the display hardware and pygame surface"""
    
    def __init__(self, resolution: Tuple[int, int] = (config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT),
                 fullscreen: bool = True):
        self.resolution = resolution
        self.fullscreen = fullscreen
        self.screen = None
        self.clock = None
        self.running = False
        
    def init_display(self) -> bool:
        """Initialize pygame and create display surface"""
        try:
            pygame.init()
            
            # Initialize the display
            if self.fullscreen:
                # For Raspberry Pi, use fullscreen mode
                self.screen = pygame.display.set_mode(self.resolution, pygame.FULLSCREEN)
            else:
                # For development/testing, use windowed mode
                self.screen = pygame.display.set_mode(self.resolution)
            
            pygame.display.set_caption("Never Stranded - GPS Navigation")
            
            # Hide mouse cursor (for touch interface)
            pygame.mouse.set_visible(False)
            
            # Initialize clock for frame rate control
            self.clock = pygame.time.Clock()
            
            self.running = True
            print(f"Display initialized: {self.resolution[0]}x{self.resolution[1]}")
            return True
            
        except pygame.error as e:
            print(f"Failed to initialize display: {e}")
            return False
    
    def get_surface(self) -> pygame.Surface:
        """Get the main display surface"""
        return self.screen
    
    def update_display(self):
        """Update the display and maintain frame rate"""
        if self.screen:
            pygame.display.flip()
            self.clock.tick(config.DISPLAY_FPS)
    
    def clear_screen(self, color: Tuple[int, int, int] = config.BACKGROUND_COLOR):
        """Clear the screen with specified color"""
        if self.screen:
            self.screen.fill(color)
    
    def draw_text(self, text: str, position: Tuple[int, int], 
                  font_size: int = 24, color: Tuple[int, int, int] = (0, 0, 0)):
        """Draw text on the screen"""
        if self.screen:
            font = pygame.font.Font(None, font_size)
            text_surface = font.render(text, True, color)
            self.screen.blit(text_surface, position)
    
    def draw_status_bar(self, gps_status: str, satellites: int, battery: Optional[int] = None):
        """Draw status information at the top of the screen"""
        if not self.screen:
            return
            
        # Status bar background
        status_height = 30
        status_rect = pygame.Rect(0, 0, self.resolution[0], status_height)
        pygame.draw.rect(self.screen, (50, 50, 50), status_rect)
        
        # GPS status
        gps_text = f"GPS: {gps_status} | Sats: {satellites}"
        self.draw_text(gps_text, (10, 8), 18, (255, 255, 255))
        
        # Battery status (if available)
        if battery is not None:
            battery_text = f"Battery: {battery}%"
            text_width = len(battery_text) * 10  # Rough estimation
            self.draw_text(battery_text, (self.resolution[0] - text_width - 10, 8), 
                          18, (255, 255, 255))
        
        # Current time
        import time
        time_text = time.strftime("%H:%M:%S")
        time_width = len(time_text) * 10
        x_pos = self.resolution[0] // 2 - time_width // 2
        self.draw_text(time_text, (x_pos, 8), 18, (255, 255, 255))
    
    def draw_coordinates(self, lat: float, lon: float):
        """Draw current coordinates at the bottom of the screen"""
        if not self.screen:
            return
            
        coord_text = f"Lat: {lat:.6f}°  Lon: {lon:.6f}°"
        text_width = len(coord_text) * 8
        x_pos = self.resolution[0] // 2 - text_width // 2
        y_pos = self.resolution[1] - 25
        
        # Background for better readability
        bg_rect = pygame.Rect(x_pos - 5, y_pos - 2, text_width + 10, 20)
        pygame.draw.rect(self.screen, (0, 0, 0, 128), bg_rect)
        
        self.draw_text(coord_text, (x_pos, y_pos), 16, (255, 255, 255))
    
    def draw_zoom_controls(self, current_zoom: int):
        """Draw zoom level indicator and controls"""
        if not self.screen:
            return
            
        # Zoom controls background
        control_width = 60
        control_height = 100
        x_pos = self.resolution[0] - control_width - 10
        y_pos = 50
        
        bg_rect = pygame.Rect(x_pos, y_pos, control_width, control_height)
        pygame.draw.rect(self.screen, (0, 0, 0, 200), bg_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), bg_rect, 2)
        
        # Zoom level text
        zoom_text = f"Zoom\n{current_zoom}"
        lines = zoom_text.split('\n')
        for i, line in enumerate(lines):
            self.draw_text(line, (x_pos + 10, y_pos + 10 + i * 20), 16, (255, 255, 255))
        
        # Zoom buttons (+ and -)
        plus_rect = pygame.Rect(x_pos + 10, y_pos + 50, 40, 20)
        minus_rect = pygame.Rect(x_pos + 10, y_pos + 75, 40, 20)
        
        pygame.draw.rect(self.screen, (100, 100, 100), plus_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), minus_rect)
        
        self.draw_text("+", (x_pos + 25, y_pos + 52), 16, (255, 255, 255))
        self.draw_text("-", (x_pos + 27, y_pos + 77), 16, (255, 255, 255))
    
    def shutdown(self):
        """Clean shutdown of display"""
        self.running = False
        pygame.quit()
        print("Display shutdown complete")

# Convenience functions for main application
def init_display() -> DisplayDriver:
    """Initialize display and return driver instance"""
    driver = DisplayDriver()
    if driver.init_display():
        return driver
    else:
        sys.exit(1)

def update_display(driver: DisplayDriver):
    """Update the display"""
    driver.update_display()
