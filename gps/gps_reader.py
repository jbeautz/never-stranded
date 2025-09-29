"""
GPS Reader Module
Handles GPS module communication and NMEA sentence parsing
"""

import serial
import pynmea2
import time
import threading
from typing import Optional, Tuple
from dataclasses import dataclass
import config

@dataclass
class GPSPosition:
    """Container for GPS position data"""
    latitude: float
    longitude: float
    altitude: float
    speed: float  # knots
    course: float  # degrees
    timestamp: str
    fix_quality: int
    satellites: int

class GPSReader:
    """GPS module interface using NMEA protocol"""
    
    def __init__(self, port: str = config.GPS_SERIAL_PORT, 
                 baud_rate: int = config.GPS_BAUD_RATE):
        self.port = port
        self.baud_rate = baud_rate
        self.serial_connection = None
        self.current_position = None
        self.running = False
        self.reader_thread = None
        
    def connect(self) -> bool:
        """Initialize serial connection to GPS module"""
        try:
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baud_rate,
                timeout=config.GPS_TIMEOUT
            )
            print(f"GPS connected on {self.port} at {self.baud_rate} baud")
            return True
        except serial.SerialException as e:
            print(f"Failed to connect to GPS module: {e}")
            return False
    
    def start_reading(self):
        """Start GPS reading in background thread"""
        if not self.serial_connection:
            if not self.connect():
                return False
                
        self.running = True
        self.reader_thread = threading.Thread(target=self._read_loop, daemon=True)
        self.reader_thread.start()
        return True
    
    def stop_reading(self):
        """Stop GPS reading and close connection"""
        self.running = False
        if self.reader_thread:
            self.reader_thread.join(timeout=2)
        if self.serial_connection:
            self.serial_connection.close()
    
    def _read_loop(self):
        """Main GPS reading loop (runs in background thread)"""
        while self.running:
            try:
                if self.serial_connection.in_waiting:
                    line = self.serial_connection.readline().decode('ascii', errors='ignore').strip()
                    self._parse_nmea_sentence(line)
                time.sleep(0.1)  # Small delay to prevent CPU spinning
            except Exception as e:
                print(f"GPS reading error: {e}")
                time.sleep(1)
    
    def _parse_nmea_sentence(self, sentence: str):
        """Parse NMEA sentence and update position if valid"""
        try:
            msg = pynmea2.parse(sentence)
            
            # Handle GGA sentences (GPS fix data)
            if isinstance(msg, pynmea2.GGA):
                if msg.latitude and msg.longitude and msg.gps_qual > 0:
                    self.current_position = GPSPosition(
                        latitude=float(msg.latitude),
                        longitude=float(msg.longitude),
                        altitude=float(msg.altitude) if msg.altitude else 0.0,
                        speed=0.0,  # GGA doesn't include speed
                        course=0.0,  # GGA doesn't include course
                        timestamp=msg.timestamp.strftime("%H:%M:%S") if msg.timestamp else "",
                        fix_quality=int(msg.gps_qual),
                        satellites=int(msg.num_sats) if msg.num_sats else 0
                    )
            
            # Handle RMC sentences (Recommended minimum data)
            elif isinstance(msg, pynmea2.RMC):
                if msg.latitude and msg.longitude and msg.status == 'A':  # 'A' = active
                    # Update existing position or create new one
                    if self.current_position:
                        self.current_position.speed = float(msg.spd_over_grnd) if msg.spd_over_grnd else 0.0
                        self.current_position.course = float(msg.true_course) if msg.true_course else 0.0
                    else:
                        self.current_position = GPSPosition(
                            latitude=float(msg.latitude),
                            longitude=float(msg.longitude),
                            altitude=0.0,
                            speed=float(msg.spd_over_grnd) if msg.spd_over_grnd else 0.0,
                            course=float(msg.true_course) if msg.true_course else 0.0,
                            timestamp=msg.timestamp.strftime("%H:%M:%S") if msg.timestamp else "",
                            fix_quality=1,  # RMC doesn't specify quality
                            satellites=0   # RMC doesn't specify sat count
                        )
                        
        except pynmea2.ParseError:
            # Ignore malformed sentences
            pass
        except Exception as e:
            print(f"NMEA parsing error: {e}")
    
    def get_current_location(self) -> Optional[GPSPosition]:
        """Get the most recent GPS position"""
        return self.current_position
    
    def has_fix(self) -> bool:
        """Check if we have a valid GPS fix"""
        return self.current_position is not None and self.current_position.fix_quality > 0

# Convenience functions for main application
def get_current_location() -> Optional[Tuple[float, float]]:
    """Get current GPS coordinates as (lat, lon) tuple"""
    # This would typically be called through a global GPS reader instance
    # For now, return None - main.py will handle the GPS reader instance
    return None

# Mock GPS data for testing without hardware
class MockGPSReader(GPSReader):
    """Mock GPS reader for testing without hardware"""
    
    def __init__(self):
        super().__init__()
        # Start in San Francisco Bay Area
        self.mock_lat = config.DEFAULT_CENTER_LAT
        self.mock_lon = config.DEFAULT_CENTER_LON
        self.mock_time = 0
        
    def connect(self) -> bool:
        print("Using mock GPS data for testing")
        return True
    
    def start_reading(self):
        self.running = True
        self.reader_thread = threading.Thread(target=self._mock_read_loop, daemon=True)
        self.reader_thread.start()
        return True
    
    def _mock_read_loop(self):
        """Simulate GPS movement for testing"""
        while self.running:
            # Simulate slow movement (like walking)
            self.mock_time += 1
            lat_offset = 0.0001 * (self.mock_time % 100) / 100  # Small movement
            lon_offset = 0.0001 * ((self.mock_time + 50) % 100) / 100
            
            self.current_position = GPSPosition(
                latitude=self.mock_lat + lat_offset,
                longitude=self.mock_lon + lon_offset,
                altitude=100.0,
                speed=2.5,  # Walking speed in knots
                course=45.0,
                timestamp=time.strftime("%H:%M:%S"),
                fix_quality=1,
                satellites=8
            )
            
            time.sleep(1)
