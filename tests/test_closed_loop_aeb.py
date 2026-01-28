"""
Closed Loop Test Cases for AEB (Automatic Emergency Braking)

These tests run complete system simulation with vehicle dynamics,
environment models, and feedback control.
"""

import pytest
import sys
from pathlib import Path
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from framework.hil_test_base import ClosedLoopTest, TestResult
from framework.signal_manager import SignalManager
from framework.scenario_engine import ScenarioEngine


class AEB_ClosedLoop_Tests(ClosedLoopTest):
    """Closed Loop tests for AEB functionality"""
    
    def setup(self):
        """Initialize test environment"""
        self.logger.info("Setting up Closed Loop test environment")
        
        # Initialize signal manager
        self.signal_manager = SignalManager(self.config)
        self.signal_manager.register_signals_from_config()
        
        # Initialize scenario engine
        self.scenario_engine = ScenarioEngine(self.config)
        
        # In real implementation: connect to AutomationDesk
        # self.automation_desk = AutomationDeskInterface()
        # self.experiment = self.automation_desk.load_experiment(...)
        # self.platform = self.automation_desk.start_platform()
        
        self.logger.info("Setup complete")
    
    def teardown(self):
        """Cleanup test environment"""
        self.logger.info("Tearing down test environment")
        
        # Stop scenario
        if hasattr(self, 'scenario_engine'):
            self.scenario_engine.stop_scenario()
        
        # Stop signal monitoring
        if hasattr(self, 'signal_manager'):
            self.signal_manager.stop_monitoring()
        
        # Save results (in real implementation)
        # self.save_measurement_data()
        # self.generate_report()
        
        self.logger.info("Teardown complete")


@pytest.mark.closedloop
@pytest.mark.aeb
class TestAEB_StaticTarget_50kph(AEB_ClosedLoop_Tests):
    """Test AEB with static target at 50 km/h"""
    
    def execute(self):
        """Execute closed loop scenario"""
        self.logger.info("Executing: Static target scenario at 50 km/h")
        
        # Initialize scenario
        scenario_params = {
            'vehicle': {
                'initial_position_x': 0.0,
                'initial_position_y': 0.0,
                'initial_speed': 50.0,  # km/h
                'initial_heading': 0.0
            },
            'target': {
                'initial_position_x': 40.0,  # 40m ahead
                'initial_position_y': 0.0,
                'initial_speed': 0.0,  # Static
                'width': 1.8,
                'height': 1.5
            }
        }
        
        self.scenario_engine.initialize_scenario(
            'StaticTarget_50kph',
            scenario_params
        )
        
        # Run scenario for up to 10 seconds or until vehicle stops
        max_duration = 10.0
        start_time = time.time()
        
        brake_pressure = 0.0
        brake_activated = False
        
        while time.time() - start_time < max_duration:
            # Get sensor data from scenario
            sensor_data = self.scenario_engine.update(
                brake_pressure=brake_pressure,
                steering_angle=0.0
            )
            
            # Update signals
            for signal_name, value in sensor_data.items():
                self.signal_manager.write_signal(signal_name, value)
            
            # Read AEB ECU outputs
            aeb_brake_request = self.signal_manager.read_signal('aeb_brake_request')
            aeb_brake_pressure = self.signal_manager.read_signal('aeb_brake_pressure')
            
            # Apply AEB brake if requested
            if aeb_brake_request == 1:
                brake_pressure = aeb_brake_pressure if aeb_brake_pressure else 100.0
                if not brake_activated:
                    brake_activated = True
                    self.test_data['brake_activation_time'] = time.time() - start_time
            else:
                brake_pressure = 0.0
            
            # Check if vehicle stopped
            if self.scenario_engine.is_vehicle_stopped():
                self.logger.info("Vehicle stopped")
                break
            
            # Check for collision
            if self.scenario_engine.check_collision():
                self.logger.warning("Collision detected!")
                break
            
            time.sleep(0.001)  # 1ms simulation step
        
        # Record final results
        summary = self.scenario_engine.get_scenario_summary()
        self.test_data.update(summary)
        self.test_data['brake_activated'] = brake_activated
        
        self.logger.info(f"Scenario complete: {summary}")
    
    def validate(self) -> TestResult:
        """Validate collision avoidance"""
        collision_occurred = self.test_data.get('collision_occurred', True)
        final_distance = self.test_data.get('final_distance', 0)
        brake_activated = self.test_data.get('brake_activated', False)
        
        self.logger.info(f"Collision occurred: {collision_occurred}")
        self.logger.info(f"Final distance: {final_distance:.2f} m")
        self.logger.info(f"Brake activated: {brake_activated}")
        
        # Pass criteria:
        # 1. No collision (final distance > 0.5m)
        # 2. Brake was activated
        criteria_passed = (
            not collision_occurred and
            final_distance > 0.5 and
            brake_activated
        )
        
        if criteria_passed:
            self.logger.info("✓ Collision avoided successfully")
            return TestResult.PASS
        else:
            self.logger.error("✗ Test failed")
            return TestResult.FAIL


@pytest.mark.closedloop
@pytest.mark.aeb
class TestAEB_MovingTarget_30kph(AEB_ClosedLoop_Tests):
    """Test AEB with moving target"""
    
    def execute(self):
        """Execute: Moving target scenario"""
        self.logger.info("Executing: Moving target scenario")
        
        scenario_params = {
            'vehicle': {
                'initial_position_x': 0.0,
                'initial_position_y': 0.0,
                'initial_speed': 80.0,  # 80 km/h
                'initial_heading': 0.0
            },
            'target': {
                'initial_position_x': 50.0,
                'initial_position_y': 0.0,
                'initial_speed': 30.0,  # 30 km/h (slower)
                'width': 1.8,
                'height': 1.5
            }
        }
        
        self.scenario_engine.initialize_scenario(
            'MovingTarget_50kph_relative',
            scenario_params
        )
        
        # Run simulation
        max_duration = 15.0
        start_time = time.time()
        brake_pressure = 0.0
        
        while time.time() - start_time < max_duration:
            sensor_data = self.scenario_engine.update(
                brake_pressure=brake_pressure,
                steering_angle=0.0
            )
            
            for signal_name, value in sensor_data.items():
                self.signal_manager.write_signal(signal_name, value)
            
            aeb_brake_request = self.signal_manager.read_signal('aeb_brake_request')
            aeb_brake_pressure = self.signal_manager.read_signal('aeb_brake_pressure')
            
            if aeb_brake_request == 1:
                brake_pressure = aeb_brake_pressure if aeb_brake_pressure else 100.0
            else:
                brake_pressure = 0.0
            
            # Stop if vehicles reach similar speed
            relative_velocity = abs(
                (self.scenario_engine.vehicle.velocity - 
                 self.scenario_engine.target.velocity)
            )
            if relative_velocity < 0.5:  # < 1.8 km/h difference
                break
            
            if self.scenario_engine.check_collision():
                break
            
            time.sleep(0.001)
        
        summary = self.scenario_engine.get_scenario_summary()
        self.test_data.update(summary)
        
        self.logger.info(f"Scenario complete: {summary}")
    
    def validate(self) -> TestResult:
        """Validate moving target scenario"""
        collision_occurred = self.test_data.get('collision_occurred', True)
        final_distance = self.test_data.get('final_distance', 0)
        
        # For moving target, we just need to avoid collision
        if not collision_occurred and final_distance > 1.0:
            self.logger.info("✓ Moving target scenario passed")
            return TestResult.PASS
        else:
            self.logger.error("✗ Collision or insufficient distance")
            return TestResult.FAIL


@pytest.mark.closedloop
@pytest.mark.aeb
@pytest.mark.parametrize("vehicle_speed", [30, 50, 80])
class TestAEB_StaticTarget_ParameterSweep(AEB_ClosedLoop_Tests):
    """Test AEB with parameter sweep (different speeds)"""
    
    def __init__(self, vehicle_speed=50):
        super().__init__()
        self.vehicle_speed = vehicle_speed
    
    def execute(self):
        """Execute parameter sweep test"""
        self.logger.info(f"Testing at {self.vehicle_speed} km/h")
        
        scenario_params = {
            'vehicle': {
                'initial_position_x': 0.0,
                'initial_position_y': 0.0,
                'initial_speed': self.vehicle_speed,
                'initial_heading': 0.0
            },
            'target': {
                'initial_position_x': 40.0,
                'initial_position_y': 0.0,
                'initial_speed': 0.0,
                'width': 1.8,
                'height': 1.5
            }
        }
        
        self.scenario_engine.initialize_scenario(
            f'StaticTarget_{self.vehicle_speed}kph',
            scenario_params
        )
        
        # Run simulation
        max_duration = 10.0
        start_time = time.time()
        brake_pressure = 0.0
        
        while time.time() - start_time < max_duration:
            sensor_data = self.scenario_engine.update(
                brake_pressure=brake_pressure,
                steering_angle=0.0
            )
            
            for signal_name, value in sensor_data.items():
                self.signal_manager.write_signal(signal_name, value)
            
            aeb_brake_request = self.signal_manager.read_signal('aeb_brake_request')
            aeb_brake_pressure = self.signal_manager.read_signal('aeb_brake_pressure')
            
            if aeb_brake_request == 1:
                brake_pressure = aeb_brake_pressure if aeb_brake_pressure else 100.0
            else:
                brake_pressure = 0.0
            
            if self.scenario_engine.is_vehicle_stopped():
                break
            
            if self.scenario_engine.check_collision():
                break
            
            time.sleep(0.001)
        
        summary = self.scenario_engine.get_scenario_summary()
        self.test_data.update(summary)
        self.test_data['test_speed'] = self.vehicle_speed
    
    def validate(self) -> TestResult:
        """Validate parameter sweep results"""
        collision_occurred = self.test_data.get('collision_occurred', True)
        final_distance = self.test_data.get('final_distance', 0)
        
        if not collision_occurred and final_distance > 0.5:
            return TestResult.PASS
        else:
            return TestResult.FAIL


# PyTest Test Functions

def test_static_target_50kph():
    """Test: AEB with static target at 50 km/h"""
    test = TestAEB_StaticTarget_50kph()
    result = test.run()
    assert result == TestResult.PASS, "Static target 50kph test failed"


def test_moving_target_30kph():
    """Test: AEB with moving target"""
    test = TestAEB_MovingTarget_30kph()
    result = test.run()
    assert result == TestResult.PASS, "Moving target test failed"


@pytest.mark.parametrize("speed", [30, 50, 80])
def test_static_target_parameter_sweep(speed):
    """Test: AEB parameter sweep at different speeds"""
    test = TestAEB_StaticTarget_ParameterSweep(vehicle_speed=speed)
    result = test.run()
    assert result == TestResult.PASS, f"Parameter sweep test failed at {speed} km/h"
