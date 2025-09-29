"""
Configuration settings for the Never Stranded GPS device
"""

# Hardware Configuration
GPS_SERIAL_PORT = "/dev/serial0"  # Raspberry Pi UART
GPS_BAUD_RATE = 9600
GPS_TIMEOUT = 1.0

# Display Configuration
DISPLAY_WIDTH = 800
DISPLAY_HEIGHT = 480
DISPLAY_FPS = 30

# Map Configuration
DEFAULT_ZOOM_LEVEL = 12
MIN_ZOOM_LEVEL = 8
MAX_ZOOM_LEVEL = 16
TILE_SIZE = 256  # Standard tile size in pixels

# Bay Area default center (San Francisco)
DEFAULT_CENTER_LAT = 37.7749
DEFAULT_CENTER_LON = -122.4194

# Map tile storage path
TILE_CACHE_DIR = "maps/bay_area_tiles"

# Touch Configuration
TOUCH_DEVICE = "/dev/input/event0"  # Adjust based on your touch device
SWIPE_THRESHOLD = 50  # pixels
ZOOM_SENSITIVITY = 0.1

# GPS Configuration
GPS_UPDATE_INTERVAL = 1.0  # seconds
POSITION_MARKER_SIZE = 10  # pixels

# Colors (RGB tuples)
BACKGROUND_COLOR = (240, 240, 240)
GPS_MARKER_COLOR = (255, 0, 0)  # Red dot for current position
WAYPOINT_COLOR = (0, 0, 255)    # Blue for dropped waypoints
