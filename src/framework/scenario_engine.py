"""
Scenario Engine for Closed Loop Testing
Manages test scenarios with dynamic vehicle and environment models
"""

import time
import math
from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging


@dataclass
class VehicleState:
    """Vehicle state information"""
    position_x: float = 0.0  # meters
    position_y: float = 0.0  # meters
    velocity: float = 0.0  # m/s
    acceleration: float = 0.0  # m/s²
    heading: float = 0.0  # radians
    timestamp: float = 0.0


@dataclass
class TargetState:
    """Target/obstacle state information"""
    position_x: float = 0.0  # meters
    position_y: float = 0.0  # meters
    velocity: float = 0.0  # m/s
    width: float = 1.8  # meters
    height: float = 1.5  # meters
    detected: bool = False


class ScenarioEngine:
    """
    Scenario execution engine for closed loop testing
    
    Manages:
    - Vehicle dynamics
    - Target/obstacle movement
    - Environmental conditions
    - Collision detection
    - TTC calculation
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize scenario engine
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # State
        self.vehicle = VehicleState()
        self.target = TargetState()
        self.simulation_time = 0.0
        self.dt = 0.001  # 1ms time step
        
        # Scenario parameters
        self.scenario_active = False
        self.scenario_name = ""
        self.scenario_params = {}
        
    def initialize_scenario(
        self,
        scenario_name: str,
        params: Dict[str, Any]
    ):
        """
        Initialize a test scenario
        
        Args:
            scenario_name: Name of scenario
            params: Scenario parameters
        """
        self.scenario_name = scenario_name
        self.scenario_params = params
        
        # Initialize vehicle
        vehicle_params = params.get('vehicle', {})
        self.vehicle = VehicleState(
            position_x=vehicle_params.get('initial_position_x', 0.0),
            position_y=vehicle_params.get('initial_position_y', 0.0),
            velocity=vehicle_params.get('initial_speed', 0.0) / 3.6,  # km/h to m/s
            acceleration=0.0,
            heading=vehicle_params.get('initial_heading', 0.0),
            timestamp=0.0
        )
        
        # Initialize target
        target_params = params.get('target', {})
        self.target = TargetState(
            position_x=target_params.get('initial_position_x', 50.0),
            position_y=target_params.get('initial_position_y', 0.0),
            velocity=target_params.get('initial_speed', 0.0) / 3.6,
            width=target_params.get('width', 1.8),
            height=target_params.get('height', 1.5),
            detected=False
        )
        
        self.simulation_time = 0.0
        self.scenario_active = True
        
        self.logger.info(
            f"Initialized scenario: {scenario_name} - "
            f"Vehicle: {self.vehicle.velocity*3.6:.1f} km/h, "
            f"Target distance: {self.get_relative_distance():.1f} m"
        )
    
    def update(
        self,
        brake_pressure: float = 0.0,
        steering_angle: float = 0.0
    ) -> Dict[str, Any]:
        """
        Update scenario state (one time step)
        
        Args:
            brake_pressure: Applied brake pressure (0-120 bar)
            steering_angle: Steering angle (radians)
            
        Returns:
            Dictionary with updated sensor values
        """
        if not self.scenario_active:
            return {}
        
        # Update vehicle dynamics
        self._update_vehicle_dynamics(brake_pressure, steering_angle)
        
        # Update target (if moving)
        self._update_target_dynamics()
        
        # Calculate sensor values
        sensor_data = self._calculate_sensor_data()
        
        # Update timestamp
        self.simulation_time += self.dt
        self.vehicle.timestamp = self.simulation_time
        
        return sensor_data
    
    def _update_vehicle_dynamics(
        self,
        brake_pressure: float,
        steering_angle: float
    ):
        """
        Update vehicle state based on control inputs
        
        Args:
            brake_pressure: Brake pressure (bar)
            steering_angle: Steering angle (rad)
        """
        # Calculate deceleration from brake pressure
        # Simplified model: max deceleration at max pressure
        max_brake_pressure = 120.0  # bar
        max_deceleration = self.config.get('aeb_parameters', {}).get(
            'vehicle', {}
        ).get('max_deceleration', 10.0)
        
        if brake_pressure > 0:
            deceleration = (brake_pressure / max_brake_pressure) * max_deceleration
            self.vehicle.acceleration = -deceleration
        else:
            # No braking - maintain speed (simplified, no drag)
            self.vehicle.acceleration = 0.0
        
        # Update velocity
        self.vehicle.velocity += self.vehicle.acceleration * self.dt
        if self.vehicle.velocity < 0:
            self.vehicle.velocity = 0
        
        # Update position (simplified straight-line motion)
        self.vehicle.position_x += self.vehicle.velocity * self.dt
        
        # For more complex scenarios, update y position based on steering
        # self.vehicle.position_y += ... (simplified, ignored for now)
    
    def _update_target_dynamics(self):
        """Update target object state"""
        # Update target position (moving target scenario)
        self.target.position_x += self.target.velocity * self.dt
    
    def _calculate_sensor_data(self) -> Dict[str, Any]:
        """
        Calculate sensor measurements
        
        Returns:
            Dictionary with sensor values
        """
        # Calculate relative distance
        relative_distance = self.get_relative_distance()
        
        # Calculate relative velocity
        relative_velocity = self.target.velocity - self.vehicle.velocity
        
        # Target detection logic (simplified)
        # In real system, would include sensor field of view, range limits, etc.
        detection_range_min = 5.0  # meters
        detection_range_max = 100.0  # meters
        
        target_detected = (
            detection_range_min <= relative_distance <= detection_range_max
        )
        self.target.detected = target_detected
        
        # Calculate Time-to-Collision (TTC)
        ttc = self.calculate_ttc()
        
        # Calculate collision risk level (0-100%)
        collision_risk = self._calculate_collision_risk(ttc, relative_distance)
        
        return {
            'radar_target_distance': relative_distance if target_detected else -1,
            'radar_target_velocity': relative_velocity if target_detected else 0,
            'camera_object_detected': 1 if target_detected else 0,
            'vehicle_speed': self.vehicle.velocity * 3.6,  # m/s to km/h
            'ttc_calculated': ttc if ttc > 0 else 999,
            'collision_risk_level': collision_risk
        }
    
    def get_relative_distance(self) -> float:
        """
        Calculate relative distance to target
        
        Returns:
            Distance in meters
        """
        dx = self.target.position_x - self.vehicle.position_x
        dy = self.target.position_y - self.vehicle.position_y
        return math.sqrt(dx**2 + dy**2)
    
    def calculate_ttc(self) -> float:
        """
        Calculate Time-to-Collision
        
        Returns:
            TTC in seconds (negative if moving apart)
        """
        relative_distance = self.get_relative_distance()
        relative_velocity = self.vehicle.velocity - self.target.velocity
        
        if relative_velocity <= 0:
            # Not approaching or moving apart
            return -1.0
        
        ttc = relative_distance / relative_velocity
        return ttc
    
    def _calculate_collision_risk(
        self,
        ttc: float,
        distance: float
    ) -> float:
        """
        Calculate collision risk level
        
        Args:
            ttc: Time-to-collision
            distance: Relative distance
            
        Returns:
            Risk level (0-100%)
        """
        if ttc < 0 or distance > 50:
            return 0.0
        
        # Risk increases as TTC decreases
        if ttc < 1.0:
            return 100.0
        elif ttc < 2.0:
            return 80.0
        elif ttc < 3.0:
            return 50.0
        else:
            return 20.0
    
    def check_collision(self) -> bool:
        """
        Check if collision occurred
        
        Returns:
            True if collision detected
        """
        distance = self.get_relative_distance()
        # Account for vehicle and target dimensions
        collision_threshold = self.target.width / 2
        return distance < collision_threshold
    
    def get_final_distance(self) -> float:
        """
        Get final distance (after vehicle stops)
        
        Returns:
            Final distance in meters
        """
        return self.get_relative_distance()
    
    def is_vehicle_stopped(self) -> bool:
        """
        Check if vehicle has stopped
        
        Returns:
            True if velocity is zero
        """
        return abs(self.vehicle.velocity) < 0.01  # ~0 m/s
    
    def stop_scenario(self):
        """Stop the current scenario"""
        self.scenario_active = False
        self.logger.info(f"Scenario stopped: {self.scenario_name}")
    
    def get_scenario_summary(self) -> Dict[str, Any]:
        """
        Get summary of scenario execution
        
        Returns:
            Dictionary with scenario results
        """
        return {
            'scenario_name': self.scenario_name,
            'simulation_time': self.simulation_time,
            'final_vehicle_velocity': self.vehicle.velocity * 3.6,  # km/h
            'final_distance': self.get_relative_distance(),
            'collision_occurred': self.check_collision(),
            'vehicle_stopped': self.is_vehicle_stopped(),
            'target_detected': self.target.detected
        }
