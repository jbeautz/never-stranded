# Never Stranded - Offline GPS + Map Device

A Raspberry Pi-based offline GPS navigation device with a Kindle-style interface for emergency situations.

## Hardware Requirements

- **Raspberry Pi 4** (recommended) or Pi 3B+
- **5" 800x480 Capacitive Touch IPS Display**
- **GY-GPS6MV2 GPS Module** (UART communication)
- MicroSD Card (32GB+ recommended for map storage)
- Power bank or car charger

## Features

- **Offline Map Rendering**: Pre-loaded raster/vector tiles (Bay Area sample included)
- **Real-time GPS Tracking**: NMEA sentence parsing with position updates
- **Touch Interface**: Swipe to pan, pinch to zoom, tap for markers
- **Low Power Design**: Optimized for extended battery life
- **Emergency Ready**: Works without cellular/internet connection

## Project Structure

```
never-stranded/
├── gps/
│   ├── __init__.py
│   └── gps_reader.py          # Parse NMEA from GPS module
├── maps/
│   ├── __init__.py
│   ├── bay_area_tiles/        # Offline raster/vector tiles
│   └── map_renderer.py        # Load and render map tiles
├── ui/
│   ├── __init__.py
│   ├── display_driver.py      # Handle screen rendering
│   └── touch_input.py         # Handle swipe, pinch, tap gestures
├── main.py                    # Main application loop
├── config.py                  # Hardware and app configuration
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Installation

1. **Enable GPS UART on Raspberry Pi**:
   ```bash
   sudo raspi-config
   # Interface Options > Serial Port > Login shell: No, Serial port hardware: Yes
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Download sample map tiles** (Bay Area):
   ```bash
   # Map tiles will be stored in maps/bay_area_tiles/
   # Format: {z}/{x}/{y}.png (standard tile server format)
   ```

4. **Run the application**:
   ```bash
   sudo python main.py
   ```

## Hardware Connections

### GPS Module (GY-GPS6MV2)
- **VCC** → Pi 5V (Pin 2)
- **GND** → Pi GND (Pin 6)
- **TX** → Pi GPIO 15 (Pin 10, UART RX)
- **RX** → Pi GPIO 14 (Pin 8, UART TX)

### Display Connection
- Connect via DSI/HDMI depending on your specific 5" display model
- Enable touch input through USB or GPIO

## Usage

1. **Power on** the device
2. **Wait for GPS fix** (may take 30s-2min outdoors)
3. **Navigate the map** using touch gestures:
   - **Pan**: Single finger drag
   - **Zoom**: Pinch in/out with two fingers
   - **Mark**: Tap to drop location markers

## Future Enhancements

- [ ] RAG model integration for survival guidance
- [ ] Offline weather/topography datasets
- [ ] USB map region downloads
- [ ] Waypoint navigation
- [ ] Emergency SOS features

## License

MIT License - Use responsibly for emergency preparedness.
