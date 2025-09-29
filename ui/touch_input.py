"""
Touch Input Module
Handles touch gestures: swipe, pinch, tap
"""

import pygame
import math
import time
from typing import Dict, List, Tuple, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import config

class GestureType(Enum):
    TAP = "tap"
    SWIPE = "swipe"
    PINCH = "pinch"
    LONG_PRESS = "long_press"

@dataclass
class TouchPoint:
    """Single touch point data"""
    id: int
    x: int
    y: int
    timestamp: float

@dataclass 
class Gesture:
    """Gesture recognition result"""
    type: GestureType
    start_pos: Tuple[int, int]
    end_pos: Tuple[int, int]
    delta: Tuple[int, int]
    distance: float
    duration: float
    scale_factor: float = 1.0  # For pinch gestures

class TouchInputHandler:
    """Handles touch input and gesture recognition"""
    
    def __init__(self):
        self.active_touches: Dict[int, TouchPoint] = {}
        self.gesture_callbacks: Dict[GestureType, List[Callable]] = {
            GestureType.TAP: [],
            GestureType.SWIPE: [],
            GestureType.PINCH: [],
            GestureType.LONG_PRESS: []
        }
        
        # Gesture thresholds
        self.swipe_threshold = config.SWIPE_THRESHOLD
        self.tap_max_duration = 0.3  # seconds
        self.long_press_duration = 1.0  # seconds
        self.pinch_threshold = 10  # minimum distance change for pinch
        
        # State tracking
        self.last_gesture_time = 0
        self.gesture_in_progress = False
        
    def register_callback(self, gesture_type: GestureType, callback: Callable):
        """Register a callback for a specific gesture type"""
        self.gesture_callbacks[gesture_type].append(callback)
    
    def process_events(self, events: List[pygame.event.Event]) -> List[Gesture]:
        """Process pygame events and return detected gestures"""
        gestures = []
        
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                # Treat mouse as touch for testing
                touch_point = TouchPoint(
                    id=0,
                    x=event.pos[0],
                    y=event.pos[1],
                    timestamp=time.time()
                )
                self.active_touches[0] = touch_point
                
            elif event.type == pygame.MOUSEBUTTONUP:
                if 0 in self.active_touches:
                    gesture = self._analyze_single_touch_gesture(self.active_touches[0], event.pos)
                    if gesture:
                        gestures.append(gesture)
                        self._trigger_callbacks(gesture)
                    del self.active_touches[0]
                    
            elif event.type == pygame.MOUSEMOTION:
                if pygame.mouse.get_pressed()[0] and 0 in self.active_touches:
                    # Update touch position for drag gestures
                    self.active_touches[0].x = event.pos[0]
                    self.active_touches[0].y = event.pos[1]
            
            # Handle multi-touch events (if supported by pygame)
            elif hasattr(pygame, 'FINGERDOWN') and event.type == pygame.FINGERDOWN:
                touch_point = TouchPoint(
                    id=event.finger_id,
                    x=int(event.x * config.DISPLAY_WIDTH),
                    y=int(event.y * config.DISPLAY_HEIGHT),
                    timestamp=time.time()
                )
                self.active_touches[event.finger_id] = touch_point
                
            elif hasattr(pygame, 'FINGERUP') and event.type == pygame.FINGERUP:
                if event.finger_id in self.active_touches:
                    end_pos = (int(event.x * config.DISPLAY_WIDTH), 
                              int(event.y * config.DISPLAY_HEIGHT))
                    
                    if len(self.active_touches) == 1:
                        # Single touch gesture
                        gesture = self._analyze_single_touch_gesture(
                            self.active_touches[event.finger_id], end_pos)
                        if gesture:
                            gestures.append(gesture)
                            self._trigger_callbacks(gesture)
                    else:
                        # Multi-touch gesture (pinch)
                        gesture = self._analyze_multi_touch_gesture()
                        if gesture:
                            gestures.append(gesture)
                            self._trigger_callbacks(gesture)
                    
                    del self.active_touches[event.finger_id]
                    
            elif hasattr(pygame, 'FINGERMOTION') and event.type == pygame.FINGERMOTION:
                if event.finger_id in self.active_touches:
                    self.active_touches[event.finger_id].x = int(event.x * config.DISPLAY_WIDTH)
                    self.active_touches[event.finger_id].y = int(event.y * config.DISPLAY_HEIGHT)
        
        return gestures
    
    def _analyze_single_touch_gesture(self, touch_point: TouchPoint, 
                                    end_pos: Tuple[int, int]) -> Optional[Gesture]:
        """Analyze single touch gesture"""
        current_time = time.time()
        duration = current_time - touch_point.timestamp
        
        start_pos = (touch_point.x, touch_point.y)
        delta = (end_pos[0] - start_pos[0], end_pos[1] - start_pos[1])
        distance = math.sqrt(delta[0]**2 + delta[1]**2)
        
        # Determine gesture type
        if duration > self.long_press_duration and distance < self.swipe_threshold:
            return Gesture(
                type=GestureType.LONG_PRESS,
                start_pos=start_pos,
                end_pos=end_pos,
                delta=delta,
                distance=distance,
                duration=duration
            )
        elif distance > self.swipe_threshold:
            return Gesture(
                type=GestureType.SWIPE,
                start_pos=start_pos,
                end_pos=end_pos,
                delta=delta,
                distance=distance,
                duration=duration
            )
        elif duration < self.tap_max_duration:
            return Gesture(
                type=GestureType.TAP,
                start_pos=start_pos,
                end_pos=end_pos,
                delta=delta,
                distance=distance,
                duration=duration
            )
        
        return None
    
    def _analyze_multi_touch_gesture(self) -> Optional[Gesture]:
        """Analyze multi-touch gesture (pinch)"""
        if len(self.active_touches) != 2:
            return None
        
        touches = list(self.active_touches.values())
        touch1, touch2 = touches[0], touches[1]
        
        # Calculate distance between touches
        current_distance = math.sqrt(
            (touch1.x - touch2.x)**2 + (touch1.y - touch2.y)**2
        )
        
        # For simplicity, we'll use a basic pinch detection
        # In a real implementation, you'd track the initial distance
        center_x = (touch1.x + touch2.x) // 2
        center_y = (touch1.y + touch2.y) // 2
        
        return Gesture(
            type=GestureType.PINCH,
            start_pos=(center_x, center_y),
            end_pos=(center_x, center_y),
            delta=(0, 0),
            distance=current_distance,
            duration=0,
            scale_factor=1.0  # Would need to track initial distance for real scale
        )
    
    def _trigger_callbacks(self, gesture: Gesture):
        """Trigger all registered callbacks for a gesture type"""
        for callback in self.gesture_callbacks[gesture.type]:
            try:
                callback(gesture)
            except Exception as e:
                print(f"Error in gesture callback: {e}")

class MapNavigationController:
    """Handles map navigation through touch gestures"""
    
    def __init__(self, map_renderer, display_driver):
        self.map_renderer = map_renderer
        self.display_driver = display_driver
        self.touch_handler = TouchInputHandler()
        
        # Current map state
        self.center_lat = config.DEFAULT_CENTER_LAT
        self.center_lon = config.DEFAULT_CENTER_LON
        self.zoom_level = config.DEFAULT_ZOOM_LEVEL
        
        # Register gesture callbacks
        self.touch_handler.register_callback(GestureType.SWIPE, self._handle_swipe)
        self.touch_handler.register_callback(GestureType.TAP, self._handle_tap)
        self.touch_handler.register_callback(GestureType.PINCH, self._handle_pinch)
        self.touch_handler.register_callback(GestureType.LONG_PRESS, self._handle_long_press)
    
    def process_input(self, events: List[pygame.event.Event]):
        """Process input events and update map accordingly"""
        gestures = self.touch_handler.process_events(events)
        return gestures
    
    def _handle_swipe(self, gesture: Gesture):
        """Handle swipe gesture - pan the map"""
        # Convert pixel movement to lat/lon offset
        screen_width, screen_height = self.display_driver.resolution
        
        # Calculate new center position based on swipe
        new_lat, new_lon = self.map_renderer.screen_to_map(
            screen_width // 2 - gesture.delta[0],
            screen_height // 2 - gesture.delta[1],
            self.center_lat, self.center_lon, self.zoom_level,
            screen_width, screen_height
        )
        
        self.center_lat = new_lat
        self.center_lon = new_lon
        print(f"Map panned to: {self.center_lat:.6f}, {self.center_lon:.6f}")
    
    def _handle_tap(self, gesture: Gesture):
        """Handle tap gesture - could drop waypoint or show info"""
        # Convert tap position to lat/lon
        screen_width, screen_height = self.display_driver.resolution
        tap_lat, tap_lon = self.map_renderer.screen_to_map(
            gesture.start_pos[0], gesture.start_pos[1],
            self.center_lat, self.center_lon, self.zoom_level,
            screen_width, screen_height
        )
        print(f"Tapped at: {tap_lat:.6f}, {tap_lon:.6f}")
    
    def _handle_pinch(self, gesture: Gesture):
        """Handle pinch gesture - zoom in/out"""
        # Simple zoom implementation
        if gesture.scale_factor > 1.1:  # Zoom in
            self.zoom_level = min(self.zoom_level + 1, config.MAX_ZOOM_LEVEL)
        elif gesture.scale_factor < 0.9:  # Zoom out
            self.zoom_level = max(self.zoom_level - 1, config.MIN_ZOOM_LEVEL)
        
        print(f"Zoom level: {self.zoom_level}")
    
    def _handle_long_press(self, gesture: Gesture):
        """Handle long press - could open context menu"""
        print(f"Long press at: {gesture.start_pos}")
    
    def get_map_center(self) -> Tuple[float, float]:
        """Get current map center coordinates"""
        return self.center_lat, self.center_lon
    
    def get_zoom_level(self) -> int:
        """Get current zoom level"""
        return self.zoom_level
    
    def set_map_center(self, lat: float, lon: float):
        """Set map center (e.g., to follow GPS)"""
        self.center_lat = lat
        self.center_lon = lon

# Convenience function for main application
def handle_touch(events: List[pygame.event.Event]) -> List[Gesture]:
    """Handle touch input and return gestures"""
    handler = TouchInputHandler()
    return handler.process_events(events)
