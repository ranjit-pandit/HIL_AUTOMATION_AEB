"""
Example AutomationDesk Python Test Sequence
This file demonstrates how to write test sequences in AutomationDesk
"""

import time

# ============================================================================
# TEST CONFIGURATION
# ============================================================================

TEST_NAME = "AEB_StaticTarget_OpenLoop"
VEHICLE_SPEED = 50.0  # km/h
TARGET_DISTANCE = 30.0  # meters
TARGET_VELOCITY = 0.0  # km/h (static)
TEST_DURATION = 5.0  # seconds
TTC_WARNING_THRESHOLD = 2.7  # seconds
TTC_BRAKE_THRESHOLD = 2.0  # seconds

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def log_info(message):
    """Log info message"""
    TestLog.Info(f"[{TEST_NAME}] {message}")

def log_error(message):
    """Log error message"""
    TestLog.Error(f"[{TEST_NAME}] {message}")

def wait_seconds(duration):
    """Wait for specified duration"""
    time.sleep(duration)

def read_aeb_signals():
    """Read all AEB ECU signals"""
    return {
        'warning_active': Variables.AEB_WarningActive.Value,
        'brake_request': Variables.AEB_BrakeRequest.Value,
        'brake_pressure': Variables.AEB_BrakePressure.Value,
        'system_status': Variables.AEB_SystemStatus.Value,
        'ttc': Variables.TTC_Calculated.Value,
        'collision_risk': Variables.CollisionRiskLevel.Value
    }

# ============================================================================
# TEST SEQUENCE
# ============================================================================

def test_setup():
    """Test setup phase"""
    log_info("Starting test setup...")
    
    # Start platform if not running
    if Platform.State != PlatformState.Running:
        log_info("Starting platform...")
        Platform.Start()
        wait_seconds(2.0)
    
    # Reset signals to initial values
    Variables.VehicleSpeed.Value = 0.0
    Variables.RadarTargetDistance.Value = 100.0  # Far away
    Variables.RadarTargetVelocity.Value = 0.0
    Variables.CameraObjectDetected.Value = False
    Variables.BrakePedalPosition.Value = 0.0
    
    wait_seconds(0.5)
    log_info("Setup complete")

def test_execute():
    """Test execution phase"""
    log_info("Starting test execution...")
    
    # Start data capture
    log_info("Starting data capture...")
    Capture.Start()
    
    # Set test scenario
    log_info(f"Setting scenario: {VEHICLE_SPEED} km/h, target at {TARGET_DISTANCE}m")
    Variables.VehicleSpeed.Value = VEHICLE_SPEED
    Variables.RadarTargetDistance.Value = TARGET_DISTANCE
    Variables.RadarTargetVelocity.Value = TARGET_VELOCITY
    Variables.CameraObjectDetected.Value = True
    
    # Monitor AEB response
    start_time = time.time()
    warning_activation_time = None
    brake_activation_time = None
    
    while time.time() - start_time < TEST_DURATION:
        elapsed = time.time() - start_time
        signals = read_aeb_signals()
        
        # Check for warning activation
        if signals['warning_active'] and warning_activation_time is None:
            warning_activation_time = elapsed
            log_info(f"Warning activated at {elapsed:.3f}s, TTC: {signals['ttc']:.2f}s")
        
        # Check for brake activation
        if signals['brake_request'] and brake_activation_time is None:
            brake_activation_time = elapsed
            log_info(f"Brake activated at {elapsed:.3f}s, TTC: {signals['ttc']:.2f}s")
        
        # Log signal values periodically
        if int(elapsed * 10) % 10 == 0:  # Every 1 second
            log_info(f"T={elapsed:.1f}s: Status={signals['system_status']}, "
                    f"TTC={signals['ttc']:.2f}s, Risk={signals['collision_risk']}%")
        
        wait_seconds(0.1)
    
    # Stop capture
    log_info("Stopping data capture...")
    Capture.Stop()
    
    # Store results for validation
    TestContext.Set("warning_time", warning_activation_time)
    TestContext.Set("brake_time", brake_activation_time)
    TestContext.Set("final_signals", signals)
    
    log_info("Test execution complete")

def test_validate():
    """Test validation phase"""
    log_info("Starting validation...")
    
    # Retrieve test results
    warning_time = TestContext.Get("warning_time")
    brake_time = TestContext.Get("brake_time")
    final_signals = TestContext.Get("final_signals")
    
    # Validation criteria
    test_passed = True
    
    # Check 1: System should be active
    if final_signals['system_status'] != 1:
        log_error("FAIL: AEB system not active")
        test_passed = False
    else:
        log_info("PASS: AEB system active")
    
    # Check 2: Warning should activate
    if warning_time is None:
        log_error("FAIL: Warning did not activate")
        test_passed = False
    else:
        log_info(f"PASS: Warning activated at {warning_time:.3f}s")
    
    # Check 3: Brake should activate
    if brake_time is None:
        log_error("FAIL: Brake did not activate")
        test_passed = False
    else:
        log_info(f"PASS: Brake activated at {brake_time:.3f}s")
    
    # Check 4: Warning before brake
    if warning_time and brake_time:
        if warning_time < brake_time:
            log_info("PASS: Warning activated before brake")
        else:
            log_error("FAIL: Brake activated before warning")
            test_passed = False
    
    # Final verdict
    if test_passed:
        log_info("=" * 50)
        log_info("TEST VERDICT: PASS")
        log_info("=" * 50)
        TestResult.Pass("All validation criteria met")
    else:
        log_error("=" * 50)
        log_error("TEST VERDICT: FAIL")
        log_error("=" * 50)
        TestResult.Fail("One or more validation criteria failed")

def test_teardown():
    """Test cleanup phase"""
    log_info("Starting teardown...")
    
    # Reset signals
    Variables.VehicleSpeed.Value = 0.0
    Variables.RadarTargetDistance.Value = 100.0
    Variables.CameraObjectDetected.Value = False
    
    log_info("Teardown complete")

# ============================================================================
# MAIN TEST EXECUTION
# ============================================================================

try:
    test_setup()
    test_execute()
    test_validate()
except Exception as e:
    log_error(f"Test execution error: {str(e)}")
    TestResult.Error(f"Test failed with exception: {str(e)}")
finally:
    test_teardown()
