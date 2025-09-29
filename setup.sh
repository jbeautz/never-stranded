#!/bin/bash

# Never Stranded Setup Script
# Sets up the offline GPS device on Raspberry Pi

echo "Setting up Never Stranded GPS Device..."

# Update system
echo "Updating system packages..."
sudo apt update

# Install Python dependencies
echo "Installing Python packages..."
pip3 install -r requirements.txt

# Enable GPS UART (Raspberry Pi specific)
if [ -f /boot/config.txt ]; then
    echo "Configuring Raspberry Pi UART for GPS..."
    
    # Enable UART
    if ! grep -q "enable_uart=1" /boot/config.txt; then
        echo "enable_uart=1" | sudo tee -a /boot/config.txt
    fi
    
    # Disable console on serial port
    sudo raspi-config nonint do_serial 2
    
    echo "UART configuration complete. Reboot required."
fi

# Create sample map tiles
echo "Creating sample map tiles..."
python3 create_sample_tiles.py

# Set up systemd service (optional)
read -p "Install as system service? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating systemd service..."
    
    cat > never-stranded.service << EOF
[Unit]
Description=Never Stranded GPS Navigation
After=multi-user.target

[Service]
Type=simple
User=pi
WorkingDirectory=$(pwd)
ExecStart=/usr/bin/python3 $(pwd)/main.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

    sudo mv never-stranded.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable never-stranded.service
    
    echo "Service installed. Start with: sudo systemctl start never-stranded"
fi

echo "Setup complete!"
echo
echo "To run the application:"
echo "  python3 main.py"
echo
echo "Controls:"
echo "  ESC/Q: Quit"
echo "  F: Toggle GPS following"
echo "  SPACE: Center on GPS position"
echo "  Touch/Mouse: Pan and zoom map"
