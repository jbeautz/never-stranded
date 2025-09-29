"""
Never Stranded - Offline GPS + Map Device
Main application entry point

Hardware: Raspberry Pi + 5" 800x480 capacitive touch IPS + GY-GPS6MV2 GPS
Goal: Load offline maps (Bay Area sample), show on screen, update position in real-time
"""

import pygame
import time
import sys
import os
from typing import Optional

# Add project modules to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import project modules
from gps.gps_reader import GPSReader, MockGPSReader
from maps.map_renderer import MapRenderer
from ui.display_driver import DisplayDriver
from ui.touch_input import MapNavigationController
import config

class NeverStrandedApp:
    """Main application class"""
    
    def __init__(self, use_mock_gps: bool = False):
        self.running = False
        self.use_mock_gps = use_mock_gps
        
        # Hardware components
        self.gps_reader = None
        self.map_renderer = None
        self.display_driver = None
        self.nav_controller = None
        
        # Application state
        self.follow_gps = True  # Whether to center map on GPS position
        self.last_gps_update = 0
        self.waypoints = []  # Store user waypoints
        
    def initialize_hardware(self) -> bool:
        """Initialize all hardware components"""
        print("Initializing Never Stranded GPS Device...")
        
        # Initialize display
        print("Initializing display...")
        self.display_driver = DisplayDriver()
        if not self.display_driver.init_display():
            print("Failed to initialize display")
            return False
        
        # Initialize map renderer
        print("Initializing map renderer...")
        self.map_renderer = MapRenderer()
        
        # Initialize GPS
        print("Initializing GPS...")
        if self.use_mock_gps:
            self.gps_reader = MockGPSReader()
        else:
            self.gps_reader = GPSReader()
        
        if not self.gps_reader.start_reading():
            print("Failed to start GPS reader")
            return False
        
        # Initialize navigation controller
        self.nav_controller = MapNavigationController(self.map_renderer, self.display_driver)
        
        print("Hardware initialization complete!")
        return True
    
    def get_current_location(self) -> Optional[tuple]:
        """Get current GPS location"""
        if self.gps_reader:
            position = self.gps_reader.get_current_location()
            if position:
                return position.latitude, position.longitude
        return None
    
    def draw_map(self, center_lat: float, center_lon: float):
        """Draw map tiles centered on given coordinates"""
        if self.map_renderer and self.display_driver:
            surface = self.display_driver.get_surface()
            zoom = self.nav_controller.get_zoom_level()
            
            # Draw map tiles
            self.map_renderer.draw_map(surface, center_lat, center_lon, zoom)
            
            # Draw GPS position marker if we have a fix
            gps_position = self.gps_reader.get_current_location()
            if gps_position:
                self.map_renderer.draw_position_marker(
                    surface, gps_position.latitude, gps_position.longitude,
                    center_lat, center_lon, zoom
                )
    
    def draw_ui_elements(self):
        """Draw UI overlay elements"""
        if not self.display_driver:
            return
            
        # Get GPS status
        gps_position = self.gps_reader.get_current_location()
        if gps_position:
            gps_status = "FIXED" if self.gps_reader.has_fix() else "SEARCHING"
            satellites = gps_position.satellites
            
            # Draw status bar
            self.display_driver.draw_status_bar(gps_status, satellites)
            
            # Draw coordinates
            self.display_driver.draw_coordinates(gps_position.latitude, gps_position.longitude)
        else:
            self.display_driver.draw_status_bar("NO GPS", 0)
        
        # Draw zoom controls
        current_zoom = self.nav_controller.get_zoom_level()
        self.display_driver.draw_zoom_controls(current_zoom)
    
    def handle_touch_input(self):
        """Process touch input events"""
        events = pygame.event.get()
        
        # Handle system events
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    self.running = False
                elif event.key == pygame.K_f:
                    # Toggle GPS following mode
                    self.follow_gps = not self.follow_gps
                    print(f"GPS following: {'ON' if self.follow_gps else 'OFF'}")
                elif event.key == pygame.K_SPACE:
                    # Center on GPS position
                    location = self.get_current_location()
                    if location:
                        self.nav_controller.set_map_center(location[0], location[1])
                        self.follow_gps = True
        
        # Process navigation gestures
        if self.nav_controller:
            gestures = self.nav_controller.process_input(events)
            
            # If user interacts with map, disable GPS following
            if gestures:
                self.follow_gps = False
    
    def update_map_center(self):
        """Update map center based on GPS position (if following enabled)"""
        if self.follow_gps:
            location = self.get_current_location()
            if location:
                current_time = time.time()
                # Only update if enough time has passed to avoid jitter
                if current_time - self.last_gps_update > config.GPS_UPDATE_INTERVAL:
                    self.nav_controller.set_map_center(location[0], location[1])
                    self.last_gps_update = current_time
    
    def run(self):
        """Main application loop"""
        if not self.initialize_hardware():
            print("Hardware initialization failed. Exiting.")
            return
        
        self.running = True
        print("Starting main loop...")
        print("Controls:")
        print("  ESC/Q: Quit")
        print("  F: Toggle GPS following")
        print("  SPACE: Center on GPS")
        print("  Touch: Pan/zoom map")
        
        try:
            while self.running:
                # Handle input
                self.handle_touch_input()
                
                # Update map center if following GPS
                self.update_map_center()
                
                # Get current map center
                center_lat, center_lon = self.nav_controller.get_map_center()
                
                # Clear screen
                self.display_driver.clear_screen()
                
                # Draw map
                self.draw_map(center_lat, center_lon)
                
                # Draw UI elements
                self.draw_ui_elements()
                
                # Update display
                self.display_driver.update_display()
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\nShutdown requested...")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Clean shutdown of all components"""
        print("Shutting down Never Stranded...")
        
        self.running = False
        
        if self.gps_reader:
            self.gps_reader.stop_reading()
        
        if self.display_driver:
            self.display_driver.shutdown()
        
        print("Shutdown complete.")

def main():
    """Main entry point"""
    # Check if running on Raspberry Pi
    try:
        with open('/proc/cpuinfo', 'r') as f:
            cpuinfo = f.read()
        is_raspberry_pi = 'Raspberry Pi' in cpuinfo
    except:
        is_raspberry_pi = False
    
    # Use mock GPS if not on Raspberry Pi or if no GPS hardware
    use_mock_gps = not is_raspberry_pi or '--mock-gps' in sys.argv
    
    if use_mock_gps:
        print("Using mock GPS data for testing")
    
    # Create and run application
    app = NeverStrandedApp(use_mock_gps=use_mock_gps)
    app.run()

if __name__ == "__main__":
    main()
