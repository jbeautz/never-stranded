# Never Stranded - Quick Start Guide

## Hardware Setup

### 1. GPS Module Connection (GY-GPS6MV2)
Connect to Raspberry Pi GPIO:
- **VCC** → Pin 2 (5V)
- **GND** → Pin 6 (GND) 
- **TX** → Pin 10 (GPIO 15, UART RX)
- **RX** → Pin 8 (GPIO 14, UART TX)

### 2. Display Connection
Connect your 5" 800x480 capacitive touch display:
- **Power**: Connect to Pi's 5V and GND
- **Display**: HDMI or DSI connection
- **Touch**: USB connection for touch input

### 3. Enable UART on Raspberry Pi
```bash
sudo raspi-config
# Choose: Interface Options > Serial Port
# Login shell over serial: No
# Serial port hardware enabled: Yes
```

## Software Installation

### 1. Clone and Setup
```bash
git clone <your-repo-url> never-stranded
cd never-stranded
chmod +x setup.sh
./setup.sh
```

### 2. Manual Installation (if setup.sh fails)
```bash
# Install Python packages
pip3 install -r requirements.txt

# Create sample map tiles
python3 create_sample_tiles.py

# Test system
python3 test_system.py
```

## Running the Application

### 1. Test Run (with mock GPS)
```bash
python3 main.py --mock-gps
```

### 2. Full Run (with real GPS hardware)
```bash
python3 main.py
```

### 3. Auto-start on boot (optional)
```bash
sudo systemctl start never-stranded
sudo systemctl enable never-stranded  # Start on boot
```

## Usage

### Controls
- **ESC/Q**: Quit application
- **F**: Toggle GPS following mode
- **SPACE**: Center map on GPS position
- **Touch/Mouse**: 
  - Single finger drag: Pan map
  - Pinch: Zoom in/out
  - Tap: Show coordinates
  - Long press: Context menu

### Status Indicators
- **Top bar**: GPS status, satellite count, time
- **Bottom**: Current coordinates
- **Right side**: Zoom controls

## Troubleshooting

### GPS Issues
- Check UART is enabled: `ls -la /dev/serial*`
- Verify GPS wiring
- Ensure GPS has clear sky view (may take 2-5 minutes for first fix)
- Use mock GPS for testing: `python3 main.py --mock-gps`

### Display Issues
- Check HDMI/DSI connections
- Verify display drivers are installed
- Try running in windowed mode for testing

### Touch Issues
- Check USB connection for touch panel
- Verify touch device path in config.py
- Test with mouse for development

### Map Tiles
- Sample tiles cover San Francisco Bay Area
- Add real tiles in `maps/bay_area_tiles/{z}/{x}/{y}.png` format
- Use tools like TileMill or download from OpenStreetMap

## Adding Real Map Data

### Option 1: Download from OpenStreetMap
```bash
# Use tools like TileDownloader or custom scripts
# Save as: maps/bay_area_tiles/{zoom}/{x}/{y}.png
```

### Option 2: Create from GIS Data
- Use QGIS with QuickMapServices plugin
- Export tiles in standard format
- Place in bay_area_tiles directory

### Option 3: Offline Map Providers
- MBTiles format support (future enhancement)
- Vector tiles for smaller storage
- Custom tile server integration

## Development

### Project Structure
```
never-stranded/
├── gps/                    # GPS module handling
├── maps/                   # Map rendering and tiles
├── ui/                     # Display and touch input
├── main.py                 # Main application
├── config.py               # Configuration settings
└── test_system.py          # System testing
```

### Testing
```bash
python3 test_system.py      # Run all tests
python3 main.py --mock-gps  # Test with simulated GPS
```

### Customization
- Edit `config.py` for hardware-specific settings
- Modify UI layouts in `ui/display_driver.py`
- Add new gestures in `ui/touch_input.py`
- Extend GPS parsing in `gps/gps_reader.py`

## Future Enhancements

- [ ] Vector tile support for smaller storage
- [ ] Offline routing and navigation
- [ ] Weather overlay data
- [ ] Emergency SOS features
- [ ] Waypoint management
- [ ] Track recording and GPX export
- [ ] Solar charging integration
- [ ] LoRa communication for emergencies
