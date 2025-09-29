#!/usr/bin/env python3
"""
Test script for Never Stranded GPS Device
Verifies all components are working correctly
"""

import sys
import os
import importlib.util

def test_imports():
    """Test if all required Python packages can be imported"""
    print("Testing Python package imports...")
    
    required_packages = [
        ('pygame', 'pygame'),
        ('serial', 'pyserial'), 
        ('pynmea2', 'pynmea2'),
        ('PIL', 'Pillow'),
        ('numpy', 'numpy')
    ]
    
    failed_imports = []
    
    for module_name, package_name in required_packages:
        try:
            __import__(module_name)
            print(f"  ✓ {module_name} ({package_name})")
        except ImportError:
            print(f"  ✗ {module_name} ({package_name}) - NOT FOUND")
            failed_imports.append(package_name)
    
    if failed_imports:
        print(f"\nMissing packages: {', '.join(failed_imports)}")
        print("Install with: pip3 install " + " ".join(failed_imports))
        return False
    
    print("All required packages found!")
    return True

def test_project_modules():
    """Test if project modules can be imported"""
    print("\nTesting project modules...")
    
    project_modules = [
        'gps.gps_reader',
        'maps.map_renderer', 
        'ui.display_driver',
        'ui.touch_input',
        'config'
    ]
    
    failed_modules = []
    
    for module_name in project_modules:
        try:
            spec = importlib.util.spec_from_file_location(
                module_name, 
                module_name.replace('.', '/') + '.py'
            )
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                print(f"  ✓ {module_name}")
            else:
                raise ImportError(f"Could not load {module_name}")
        except Exception as e:
            print(f"  ✗ {module_name} - ERROR: {e}")
            failed_modules.append(module_name)
    
    if failed_modules:
        print(f"\nFailed modules: {', '.join(failed_modules)}")
        return False
    
    print("All project modules loaded successfully!")
    return True

def test_file_structure():
    """Test if all required files and directories exist"""
    print("\nTesting file structure...")
    
    required_paths = [
        'gps/',
        'gps/__init__.py',
        'gps/gps_reader.py',
        'maps/',
        'maps/__init__.py', 
        'maps/map_renderer.py',
        'maps/bay_area_tiles/',
        'ui/',
        'ui/__init__.py',
        'ui/display_driver.py',
        'ui/touch_input.py',
        'main.py',
        'config.py',
        'requirements.txt',
        'README.md'
    ]
    
    missing_paths = []
    
    for path in required_paths:
        if os.path.exists(path):
            print(f"  ✓ {path}")
        else:
            print(f"  ✗ {path} - NOT FOUND")
            missing_paths.append(path)
    
    if missing_paths:
        print(f"\nMissing files/directories: {', '.join(missing_paths)}")
        return False
    
    print("All required files and directories found!")
    return True

def test_map_tiles():
    """Test if sample map tiles were created"""
    print("\nTesting map tiles...")
    
    tile_base = 'maps/bay_area_tiles'
    tiles_found = 0
    
    for zoom in range(10, 15):
        zoom_dir = os.path.join(tile_base, str(zoom))
        if os.path.exists(zoom_dir):
            for x_dir in os.listdir(zoom_dir):
                x_path = os.path.join(zoom_dir, x_dir)
                if os.path.isdir(x_path):
                    for tile_file in os.listdir(x_path):
                        if tile_file.endswith('.png'):
                            tiles_found += 1
    
    print(f"  Found {tiles_found} tile files")
    
    if tiles_found > 0:
        print("  ✓ Sample map tiles available")
        return True
    else:
        print("  ✗ No map tiles found")
        print("  Run: python3 create_sample_tiles.py")
        return False

def test_hardware_access():
    """Test hardware access (GPS serial port, display)"""
    print("\nTesting hardware access...")
    
    # Test GPS serial port
    gps_ports = ['/dev/serial0', '/dev/ttyS0', '/dev/ttyAMA0']
    gps_available = False
    
    for port in gps_ports:
        if os.path.exists(port):
            print(f"  ✓ GPS serial port available: {port}")
            gps_available = True
            break
    
    if not gps_available:
        print("  ! No GPS serial ports found (will use mock GPS)")
    
    # Test display (pygame initialization)
    try:
        import pygame
        pygame.init()
        # Try to create a small test surface
        test_surface = pygame.Surface((100, 100))
        pygame.quit()
        print("  ✓ Pygame display system working")
        display_available = True
    except Exception as e:
        print(f"  ✗ Display system error: {e}")
        display_available = False
    
    return display_available

def run_basic_functionality_test():
    """Run a basic functionality test"""
    print("\nRunning basic functionality test...")
    
    try:
        # Import main application
        from main import NeverStrandedApp
        
        # Create app instance with mock GPS
        app = NeverStrandedApp(use_mock_gps=True)
        
        print("  ✓ Application instance created")
        
        # Test GPS reader
        from gps.gps_reader import MockGPSReader
        gps = MockGPSReader()
        if gps.start_reading():
            print("  ✓ Mock GPS reader started")
            
            # Wait a moment for mock data
            import time
            time.sleep(1)
            
            position = gps.get_current_location()
            if position:
                print(f"  ✓ GPS position received: {position.latitude:.6f}, {position.longitude:.6f}")
            else:
                print("  ! No GPS position data yet")
            
            gps.stop_reading()
        else:
            print("  ✗ Failed to start GPS reader")
            return False
        
        # Test map renderer
        from maps.map_renderer import MapRenderer
        renderer = MapRenderer()
        print("  ✓ Map renderer initialized")
        
        print("Basic functionality test passed!")
        return True
        
    except Exception as e:
        print(f"  ✗ Functionality test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Never Stranded GPS Device - System Test")
    print("=" * 50)
    
    tests = [
        ("Python Imports", test_imports),
        ("Project Modules", test_project_modules), 
        ("File Structure", test_file_structure),
        ("Map Tiles", test_map_tiles),
        ("Hardware Access", test_hardware_access),
        ("Basic Functionality", run_basic_functionality_test)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} FAILED")
    
    print(f"\n{'='*50}")
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready.")
        print("\nTo run the application:")
        print("  python3 main.py")
        return 0
    else:
        print("❌ Some tests failed. Please resolve issues before running.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
