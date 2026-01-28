"""
Simple AEB Closed Loop Test Example

This example demonstrates:
1. Using connection classes for AutomationDesk and CANoe
2. Running a closed loop AEB scenario
3. Validating collision avoidance

Scenario: Vehicle at 50km/h approaching static target at 30m
Expected: AEB activates and prevents collision
"""

import sys
from pathlib import Path
import time

# Add paths
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from framework.closedloop_test_base import ClosedLoopTestBase, TestResult


class SimpleAEBTest(ClosedLoopTestBase):
    """
    Simple AEB collision avoidance test
    
    Test Flow:
    1. Setup connections to AutomationDesk and CANoe
    2. Initialize scenario with vehicle at 50 km/h
    3. Run simulation until vehicle stops or collision
    4. Validate that collision was avoided
    """
    
    def __init__(self):
        super().__init__(
            test_name="SimpleAEB_50kph_StaticTarget",
            automationdesk_workspace="C:/dSPACE/AEB_Workspace",
            canoe_config="C:/CANoe/AEB_Test.cfg",
            use_canoe=True  # Enable CANoe for CAN communication
        )
        
        # Test-specific configuration
        self.vehicle_speed = 50.0  # km/h
        self.target_distance = 30.0  # meters
        self.simulation_time_limit = 10.0  # seconds
    
    def get_experiment_name(self) -> str:
        """Return AutomationDesk experiment name"""
        return "AEB_ClosedLoop_StaticTarget"
    
    def get_scenario_parameters(self):
        """Define scenario parameters"""
        return {
            'vehicle': {
                'initial_position_x': 0.0,
                'initial_position_y': 0.0,
                'initial_speed': self.vehicle_speed,
                'initial_heading': 0.0
            },
            'target': {
                'initial_position_x': self.target_distance,
                'initial_position_y': 0.0,
                'initial_speed': 0.0,  # Static target
                'width': 1.8,
                'height': 1.5
            }
        }
    
    def execute_scenario(self):
        """
        Execute closed loop scenario
        
        Flow:
        1. Initialize scenario in ScenarioEngine
        2. Start data capture
        3. Run simulation loop:
           - Update scenario (vehicle dynamics)
           - Write sensor values to HIL (AutomationDesk)
           - Read AEB outputs from HIL
           - Send CAN signals (CANoe)
           - Apply brake to scenario
        4. Stop when vehicle stops or collision
        5. Stop data capture
        """
        self.logger.info("Executing AEB closed loop scenario")
        
        # 1. Initialize scenario
        params = self.get_scenario_parameters()
        self.scenario_engine.initialize_scenario(
            scenario_name=self.test_name,
            params=params
        )
        
        # 2. Start data capture
        self.ad_connection.start_capture()
        
        # 3. Run simulation loop
        start_time = time.time()
        brake_pressure = 0.0
        brake_activated = False
        brake_activation_time = None
        
        self.logger.info(f"Starting simulation: {self.vehicle_speed} km/h, target at {self.target_distance}m")
        
        while True:
            elapsed = time.time() - start_time
            
            # Check timeout
            if elapsed > self.simulation_time_limit:
                self.logger.warning("Simulation timeout reached")
                break
            
            # Update scenario (vehicle dynamics, sensors)
            sensor_data = self.scenario_engine.update(
                brake_pressure=brake_pressure,
                steering_angle=0.0
            )
            
            # Write sensor values to AutomationDesk
            self.write_ad_variable('VehicleSpeed', sensor_data['vehicle_speed'])
            self.write_ad_variable('RadarTargetDistance', sensor_data['radar_target_distance'])
            self.write_ad_variable('RadarTargetVelocity', sensor_data['radar_target_velocity'])
            self.write_ad_variable('CameraObjectDetected', sensor_data['camera_object_detected'])
            
            # Read AEB ECU outputs from AutomationDesk
            aeb_warning = self.read_ad_variable('AEB_WarningActive')
            aeb_brake_request = self.read_ad_variable('AEB_BrakeRequest')
            aeb_brake_pressure = self.read_ad_variable('AEB_BrakePressure')
            
            # Send CAN signals (optional - if ECU communicates via CAN)
            if self.use_canoe:
                # Send vehicle speed on CAN
                self.write_can_signal('VehicleData', 'Speed', sensor_data['vehicle_speed'])
                
                # Read AEB status from CAN (if ECU sends via CAN)
                # aeb_status = self.read_can_signal('AEB_Status', 'SystemActive')
            
            # Apply brake pressure from AEB
            if aeb_brake_request:
                brake_pressure = aeb_brake_pressure if aeb_brake_pressure else 100.0
                if not brake_activated:
                    brake_activated = True
                    brake_activation_time = elapsed
                    self.logger.info(f"AEB activated at t={elapsed:.2f}s, TTC={sensor_data.get('ttc_calculated', 0):.2f}s")
            else:
                brake_pressure = 0.0
            
            # Log status every 0.5 seconds
            if int(elapsed * 2) % 2 == 0:  # Every 0.5s
                distance = self.scenario_engine.get_relative_distance()
                velocity = self.scenario_engine.vehicle.velocity * 3.6  # m/s to km/h
                self.logger.info(
                    f"t={elapsed:.1f}s | Speed={velocity:.1f} km/h | "
                    f"Distance={distance:.1f}m | Brake={brake_pressure:.0f} bar"
                )
            
            # Check stop conditions
            if self.scenario_engine.is_vehicle_stopped():
                self.logger.info("Vehicle has stopped")
                break
            
            if self.scenario_engine.check_collision():
                self.logger.warning("Collision detected!")
                break
            
            # Sleep for simulation timestep
            time.sleep(0.001)  # 1ms
        
        # 4. Stop data capture
        self.ad_connection.stop_capture()
        
        # 5. Store results for validation
        summary = self.scenario_engine.get_scenario_summary()
        self.test_data.update(summary)
        self.test_data['brake_activated'] = brake_activated
        self.test_data['brake_activation_time'] = brake_activation_time
        
        self.logger.info(f"Scenario complete: {summary}")
    
    def validate_results(self) -> TestResult:
        """
        Validate test results
        
        Pass criteria:
        1. Brake was activated
        2. No collision occurred
        3. Final distance > 0.5m (safety margin)
        """
        self.logger.info("Validating test results...")
        
        # Extract results
        collision_occurred = self.test_data.get('collision_occurred', True)
        final_distance = self.test_data.get('final_distance', 0)
        brake_activated = self.test_data.get('brake_activated', False)
        brake_activation_time = self.test_data.get('brake_activation_time')
        
        # Log results
        self.logger.info(f"Results:")
        self.logger.info(f"  - Brake activated: {brake_activated}")
        self.logger.info(f"  - Brake activation time: {brake_activation_time:.2f}s" if brake_activation_time else "  - Brake activation time: N/A")
        self.logger.info(f"  - Collision occurred: {collision_occurred}")
        self.logger.info(f"  - Final distance: {final_distance:.2f}m")
        
        # Validate criteria
        criteria_passed = True
        
        # Criterion 1: Brake must activate
        if not brake_activated:
            self.logger.error("✗ FAIL: AEB brake did not activate")
            criteria_passed = False
        else:
            self.logger.info("✓ PASS: AEB brake activated")
        
        # Criterion 2: No collision
        if collision_occurred:
            self.logger.error("✗ FAIL: Collision occurred")
            criteria_passed = False
        else:
            self.logger.info("✓ PASS: Collision avoided")
        
        # Criterion 3: Safety margin
        if final_distance < 0.5:
            self.logger.error(f"✗ FAIL: Final distance {final_distance:.2f}m < 0.5m (safety margin)")
            criteria_passed = False
        else:
            self.logger.info(f"✓ PASS: Final distance {final_distance:.2f}m > 0.5m")
        
        # Final verdict
        if criteria_passed:
            self.logger.info("=" * 60)
            self.logger.info("TEST VERDICT: PASS")
            self.logger.info("=" * 60)
            return TestResult.PASS
        else:
            self.logger.error("=" * 60)
            self.logger.error("TEST VERDICT: FAIL")
            self.logger.error("=" * 60)
            return TestResult.FAIL


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    """
    Run the simple AEB test
    
    This demonstrates:
    - Connection management
    - Closed loop test execution
    - Integration with AutomationDesk and CANoe
    """
    
    # Configure logging
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and run test
    test = SimpleAEBTest()
    result = test.run()
    
    # Print result
    print("\n" + "=" * 60)
    print(f"Test Result: {result.value}")
    print("=" * 60)
    
    # Exit with appropriate code
    sys.exit(0 if result == TestResult.PASS else 1)
