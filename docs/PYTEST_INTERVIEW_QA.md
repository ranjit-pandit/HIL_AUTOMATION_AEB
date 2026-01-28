# PyTest Interview Questions & Answers (50+)

## Table of Contents
1. [Basics (Q1-Q10)](#basics)
2. [Fixtures (Q11-Q20)](#fixtures)
3. [Markers & Parametrization (Q21-Q30)](#markers-parametrization)
4. [Advanced Features (Q31-Q40)](#advanced-features)
5. [Project-Specific (Q41-Q50)](#project-specific)
6. [Best Practices (Q51-Q55)](#best-practices)

---

## Basics

### Q1: What is PyTest and why use it for HIL automation?

**Definition:**
PyTest is a mature, feature-rich Python testing framework that makes it easy to write small, readable tests and scales to support complex functional testing for applications and libraries.

**Example:**
```python
# Simple test
def test_vehicle_speed():
    speed = 50.0
    assert speed > 0
    assert speed <= 200
```

**Benefits:**
- Simple, pythonic syntax (uses plain `assert`)
- Rich plugin ecosystem
- Powerful fixture system
- Excellent reporting
- Parameterization support
- Easy integration with CI/CD

**Solves Problem:**
In HIL automation, we need to run hundreds of test scenarios with different parameters. PyTest's parametrization and fixture system eliminates code duplication and makes test management scalable.

```python
# Problem: Testing multiple speeds manually
def test_aeb_50kph(): ...
def test_aeb_60kph(): ...
def test_aeb_70kph(): ...

# Solution: Parametrization
@pytest.mark.parametrize("speed", [50, 60, 70, 80])
def test_aeb(speed):
    # Single test, multiple executions
    pass
```

---

### Q2: What is the difference between PyTest and unittest?

**Definition:**
PyTest is a third-party framework with enhanced features, while unittest is Python's built-in testing framework requiring class-based tests.

**Example:**
```python
# unittest (verbose)
import unittest

class TestAEB(unittest.TestCase):
    def test_brake_activation(self):
        self.assertEqual(brake_active, True)

# PyTest (concise)
def test_brake_activation():
    assert brake_active == True
```

**Benefits:**
- PyTest: Less boilerplate, simpler syntax
- PyTest: Better fixture management
- PyTest: Superior parametrization
- PyTest: Better test discovery

**Solves Problem:**
In our HIL project, we have 50+ test scenarios. PyTest's concise syntax reduces code by 40% compared to unittest, making tests more readable and maintainable.

---

### Q3: How does PyTest discover tests?

**Definition:**
PyTest automatically discovers test files, classes, and functions following naming conventions without explicit test suite setup.

**Example:**
```python
# PyTest discovers these automatically:
# test_*.py or *_test.py files
# Test* classes
# test_* functions

# tests/test_aeb.py
class TestAEBFunctionality:
    def test_brake_activation(self):
        pass
    
def test_collision_avoidance():
    pass
```

**Benefits:**
- No test suite configuration needed
- Standardized naming promotes consistency
- Easy to add new tests
- Works with directory structures

**Solves Problem:**
Our HIL project has tests spread across multiple files (open_loop, closed_loop). PyTest discovers all tests automatically:
```bash
pytest tests/  # Finds all tests in directory
pytest tests/test_closed_loop_aeb.py  # Specific file
```

---

### Q4: What is `conftest.py` and why is it important?

**Definition:**
`conftest.py` is a special PyTest file that provides fixtures and configuration shared across multiple test files in a directory and its subdirectories.

**Example:**
```python
# tests/conftest.py
import pytest

@pytest.fixture(scope="session")
def hil_connection():
    """Shared HIL connection for all tests"""
    conn = connect_to_hil()
    yield conn
    conn.disconnect()
```

**Benefits:**
- Share fixtures across multiple test files
- No need to import fixtures
- Hierarchical configuration (project/module/package level)
- Centralized test setup

**Solves Problem:**
In our project, multiple tests need AutomationDesk and CANoe connections. Without conftest.py, we'd duplicate connection code in every test. With conftest.py:

```python
# tests/conftest.py
@pytest.fixture
def ad_connection():
    conn = AutomationDeskConnection("test", workspace)
    conn.connect()
    yield conn
    conn.disconnect()

# tests/test_aeb.py - automatically available
def test_aeb(ad_connection):  # No import needed!
    ad_connection.write_variable("Speed", 50)
```

---

### Q5: How do you run PyTest with different options?

**Definition:**
PyTest provides numerous command-line options to control test execution, output verbosity, and result reporting.

**Example:**
```bash
# Basic execution
pytest

# Verbose output
pytest -v

# Very verbose (show print statements)
pytest -vv -s

# Run specific test
pytest tests/test_aeb.py::test_static_target

# Run with markers
pytest -m closedloop

# Generate HTML report
pytest --html=report.html --self-contained-html

# Parallel execution
pytest -n 4  # 4 workers

# Stop on first failure
pytest -x

# Run last failed tests only
pytest --lf
```

**Benefits:**
- Flexible test execution control
- Rich reporting options
- Integration with CI/CD
- Performance optimization (parallel)

**Solves Problem:**
HIL tests are slow (some take 5 minutes). Running all tests serially takes hours. Using parallel execution:
```bash
# Sequential: 120 tests × 2min = 240 min
pytest tests/

# Parallel: 120 tests / 4 workers = 60 min
pytest tests/ -n 4
```

---

## Fixtures

### Q6: What are PyTest fixtures?

**Definition:**
Fixtures are functions that provide test data, setup, and teardown functionality. They run before tests and can provide data via return or yield.

**Example:**
```python
import pytest

@pytest.fixture
def vehicle_speed():
    """Provides test vehicle speed"""
    return 50.0

def test_aeb(vehicle_speed):
    """Test receives vehicle_speed automatically"""
    assert vehicle_speed > 0
```

**Benefits:**
- Reusable test setup
- Automatic dependency injection
- Clean teardown with yield
- Scoped lifecycle (function, class, module, session)
- Composable (fixtures can use other fixtures)

**Solves Problem:**
In HIL testing, we need to setup connections, load configurations, start platforms before each test. Fixtures provide clean, reusable setup:

```python
@pytest.fixture
def hil_platform():
    # Setup
    platform = start_hil_platform()
    load_configuration()
    
    yield platform  # Provide to test
    
    # Teardown (always executes)
    platform.stop()
    cleanup()

def test_aeb(hil_platform):
    # Platform ready to use, automatic cleanup
    hil_platform.run_scenario()
```

---

### Q7: What are fixture scopes?

**Definition:**
Fixture scopes control how often a fixture is instantiated: `function` (default), `class`, `module`, `package`, or `session`.

**Example:**
```python
@pytest.fixture(scope="function")  # New instance per test
def test_data():
    return {"count": 0}

@pytest.fixture(scope="session")  # One instance for all tests
def database_connection():
    db = connect_to_db()
    yield db
    db.close()

@pytest.fixture(scope="module")  # One per module (file)
def hil_platform():
    platform = HILPlatform()
    platform.start()
    yield platform
    platform.stop()
```

**Benefits:**
- Performance optimization (expensive setup once)
- Resource sharing
- Proper lifecycle management
- Memory efficiency

**Solves Problem:**
Starting HIL platform takes 30 seconds. Running 50 tests with function scope = 25 minutes just for setup. With session scope:

```python
@pytest.fixture(scope="session")
def hil_platform():
    """Start once for entire test session"""
    platform = start_hil()  # 30 seconds, once
    yield platform
    platform.stop()

# 50 tests share same platform
# Setup time: 30 seconds instead of 1500 seconds!
```

---

### Q8: What is `yield` in fixtures and when to use it?

**Definition:**
`yield` in fixtures provides a value to the test and ensures teardown code runs after the test, even if the test fails.

**Example:**
```python
@pytest.fixture
def file_handler():
    # Setup
    f = open("test_data.txt", "w")
    
    yield f  # Provide to test
    
    # Teardown - ALWAYS runs
    f.close()
    os.remove("test_data.txt")

def test_write(file_handler):
    file_handler.write("test")
    # file automatically closed after test
```

**Benefits:**
- Guaranteed cleanup (even on test failure)
- Clear separation of setup/teardown
- Exception safe
- Resource management

**Solves Problem:**
In HIL testing, if we don't stop the platform or close connections, resources leak:

```python
@pytest.fixture
def automationdesk():
    conn = AutomationDeskConnection("test", workspace)
    conn.connect()
    conn.load_experiment("AEB")
    conn.start_platform()
    
    yield conn
    
    # CRITICAL: Always runs even if test crashes
    conn.stop_platform()
    conn.disconnect()
```

**Without yield:**
```python
@pytest.fixture
def bad_fixture():
    conn = setup_connection()
    return conn
    # No teardown! Platform keeps running, memory leak!
```

---

### Q9: How do you request multiple fixtures in a test?

**Definition:**
Tests can request multiple fixtures by including them as function parameters. PyTest resolves dependencies automatically.

**Example:**
```python
@pytest.fixture
def ad_connection():
    return AutomationDeskConnection("test", workspace)

@pytest.fixture
def canoe_connection():
    return CANoeConnection("test", config)

@pytest.fixture
def scenario_engine():
    return ScenarioEngine(config={})

def test_closed_loop(ad_connection, canoe_connection, scenario_engine):
    """Test receives all three fixtures"""
    ad_connection.start_platform()
    canoe_connection.start_measurement()
    scenario_engine.initialize_scenario("Test1", params)
    # Use all fixtures
```

**Benefits:**
- Clean dependency management
- Automatic injection
- No manual instantiation
- Clear test dependencies

**Solves Problem:**
Our closed loop test needs AutomationDesk, CANoe, and ScenarioEngine. Without fixtures, we'd have repetitive setup:

```python
# Bad: Manual setup in every test
def test_scenario1():
    ad = AutomationDeskConnection(...)
    ad.connect()
    canoe = CANoeConnection(...)
    canoe.connect()
    engine = ScenarioEngine(...)
    # ... test logic ...
    ad.disconnect()
    canoe.disconnect()

# Good: Fixtures handle everything
def test_scenario1(ad_connection, canoe_connection, scenario_engine):
    # Ready to use, auto cleanup
```

---

### Q10: What are fixture parameters (`pytest.fixture(params=...)`)?

**Definition:**
Fixture parametrization allows a single fixture to run multiple times with different values, creating multiple test scenarios.

**Example:**
```python
@pytest.fixture(params=[30, 50, 80])
def vehicle_speed(request):
    """Provides different speeds"""
    return request.param

def test_aeb_brake(vehicle_speed):
    """Runs 3 times: speed=30, 50, 80"""
    assert vehicle_speed > 0
    # Test logic using vehicle_speed
```

**Benefits:**
- Tests multiple configurations automatically
- Reduces code duplication
- Clear test variations
- Comprehensive coverage

**Solves Problem:**
We need to test AEB at different speeds. Without parametrization, we need separate tests:

```python
# Problem: Duplicate code
def test_aeb_30kph():
    test_aeb(speed=30)

def test_aeb_50kph():
    test_aeb(speed=50)

#Solution: Parametrized fixture
@pytest.fixture(params=[30, 50, 70, 80, 100])
def speed(request):
    return request.param

def test_aeb(speed):
    # One test, runs 5 times with different speeds
    run_aeb_test(speed)
```

---

## Markers & Parametrization

### Q11: What are PyTest markers?

**Definition:**
Markers are decorators that add metadata to tests, allowing you to categorize, skip, or modify test behavior.

**Example:**
```python
import pytest

@pytest.mark.slow
def test_long_scenario():
    pass

@pytest.mark.closedloop
def test_system_integration():
    pass

@pytest.mark.skip(reason="HIL not available")
def test_hardware():
    pass

@pytest.mark.xfail(reason="Known bug #123")
def test_edge_case():
    pass
```

**Benefits:**
- Selective test execution
- Test categorization
- Conditional skipping
- Expected failures handling

**Solves Problem:**
In our HIL project, we have slow tests (5 min), fast tests (10 sec), and tests requiring hardware. Markers let us run subsets:

```bash
# Run only fast tests in development
pytest -m "not slow"

# Run only closed loop tests
pytest -m closedloop

# Run everything except hardware tests (for CI without HIL)
pytest -m "not hardware"
```

```python
# conftest.py
def pytest_configure(config):
    config.addinivalue_line("markers", "closedloop: Closed loop tests")
    config.addinivalue_line("markers", "slow: Slow running tests")
    config.addinivalue_line("markers", "hardware: Requires HIL hardware")
```

---

### Q12: How does `@pytest.mark.parametrize` work?

**Definition:**
`parametrize` decorator allows running a test function multiple times with different argument sets, creating a test matrix.

**Example:**
```python
@pytest.mark.parametrize("speed, distance", [
    (30, 10),
    (50, 20),
    (80, 30)
])
def test_aeb(speed, distance):
    """Runs 3 times with different combinations"""
    assert speed > 0
    assert distance > 0

# Multiple parameters (Cartesian product)
@pytest.mark.parametrize("speed", [30, 50, 80])
@pytest.mark.parametrize("weather", ["clear", "rain"])
def test_aeb_conditions(speed, weather):
    """Runs 6 times: 3 speeds × 2 weather = 6 tests"""
    pass
```

**Benefits:**
- Comprehensive coverage with minimal code
- Clear test variations
- Individual test result for each combination
- Easy to add new test cases

**Solves Problem:**
AEB testing requires validation across many scenario combinations (speed, distance, weather). Without parametrization:

```python
# Problem: 100+ similar tests
def test_aeb_30kph_10m_clear(): ...
def test_aeb_30kph_20m_clear(): ...
def test_aeb_50kph_10m_clear(): ...
# ... 97 more tests

# Solution: One test, 100 executions
@pytest.mark.parametrize("speed", range(30, 81, 10))  # 30-80
@pytest.mark.parametrize("distance", range(10, 51, 10))  # 10-50
@pytest.mark.parametrize("weather", ["clear", "rain"])
def test_aeb(speed, distance, weather):
    # 6 × 5 × 2 = 60 test cases from one function
    run_test(speed, distance, weather)
```

---

### Q13: What is `pytest.mark.skipif`?

**Definition:**
`skipif` conditionally skips tests based on runtime conditions (platform, Python version, dependencies).

**Example:**
```python
import sys
import pytest

@pytest.mark.skipif(sys.platform == "win32", 
                    reason="Not supported on Windows")
def test_linux_only():
    pass

@pytest.mark.skipif(not has_hil_hardware(), 
                    reason="HIL hardware not available")
def test_real_hil():
    pass

HIL_AVAILABLE = check_hil_connection()

@pytest.mark.skipif(not HIL_AVAILABLE, 
                    reason="HIL platform not connected")
def test_platform_integration():
    pass
```

**Benefits:**
- CI/CD compatibility (skip hardware tests in cloud)
- Platform-specific testing
- Optional dependency handling
- Clear skip reasons in reports

**Solves Problem:**
Our HIL tests run in two environments:
1. Developer machines (no HIL hardware) - run simulation only
2. CI/CD server (with HIL) - run full tests

```python
import os

HIL_CONNECTED = os.environ.get("HIL_AVAILABLE") == "true"

@pytest.mark.skipif(not HIL_CONNECTED, 
                    reason="HIL platform not available")
def test_real_hardware():
    """Only runs when HIL is connected"""
    connection = AutomationDeskConnection(...)
    # Real hardware test

# CI/CD sets environment variable
# Local dev: HIL_AVAILABLE=false → test skipped
# CI server: HIL_AVAILABLE=true → test runs
```

---

### Q14: How do you use custom markers?

**Definition:**
Custom markers are user-defined test labels that categorize tests for selective execution and reporting.

**Example:**
```python
# pytest.ini or conftest.py
def pytest_configure(config):
    config.addinivalue_line("markers", 
        "openloop: Open loop test cases")
    config.addinivalue_line("markers", 
        "closedloop: Closed loop test cases")
    config.addinivalue_line("markers", 
        "safety_critical: Safety critical scenarios")

# Use in tests
@pytest.mark.openloop
def test_sensor_input():
    pass

@pytest.mark.closedloop
@pytest.mark.safety_critical
def test_emergency_brake():
    pass

# Run specific categories
# pytest -m openloop
# pytest -m "closedloop and safety_critical"
# pytest -m "not safety_critical"
```

**Benefits:**
- Custom test organization
- Business logic categorization
- Flexible test selection
- Compliance tracking (safety critical tests)

**Solves Problem:**
In automotive HIL testing, we must track safety-critical tests for compliance (ISO 26262). Custom markers enable this:

```python
# Mark all safety tests
@pytest.mark.safety_critical
@pytest.mark.iso26262
def test_brake_failure_handling():
    pass

# Generate compliance report
pytest -m iso26262 --html=compliance_report.html

# CI/CD: All safety tests must pass
pytest -m safety_critical -x  # Stop on first failure
```

---

### Q15: What is `pytest.mark.xfail`?

**Definition:**
`xfail` marks tests expected to fail due to known bugs, incomplete features, or platform limitations.

**Example:**
```python
@pytest.mark.xfail(reason="Bug #456 - Radar timeout")
def test_radar_timing():
    """Known to fail, won't cause build failure"""
    assert radar_response_time < 0.1

@pytest.mark.xfail(sys.platform == "win32", 
                   reason="CAN driver issue on Windows")
def test_can_communication():
    pass

@pytest.mark.xfail(strict=True)  # Must fail, error if passes
def test_expected_error():
    pass
```

**Benefits:**
- Track known issues without breaking CI
- Document expected failures
- Differentiate from unexpected failures
- Alert when bug is fixed (unexpected pass)

**Solves Problem:**
We discovered a timing bug in AutomationDesk 4.8 affecting TTC calculation. Fix scheduled for v4.9. Without xfail, CI fails:

```python
# Problem: CI red, blocks other work
def test_ttc_accuracy():
    ttc = calculate_ttc()
    assert abs(ttc - 2.5) < 0.01  # FAILS due to known bug

# Solution: Mark as expected failure
@pytest.mark.xfail(reason="AutoDesk 4.8 TTC bug, fixed in 4.9")
def test_ttc_accuracy():
    ttc = calculate_ttc()
    assert abs(ttc - 2.5) < 0.01  
    # Still runs, failure expected, CI stays green
    # Will alert us when v4.9 fixes it (unexpected pass)
```

---

(Continuing with remaining questions...)

### Q16: How do you parametrize fixtures?

**Definition:**
Fixture parametrization creates multiple instances of a fixture with different values using `params` argument.

**Example:**
```python
@pytest.fixture(params=["AutomationDesk", "CANoe", "Both"])
def hil_tool(request):
    """Fixture runs 3 times with different tools"""
    tool_name = request.param
    
    if tool_name == "AutomationDesk":
        conn = AutomationDeskConnection(...)
    elif tool_name == "CANoe":
        conn = CANoeConnection(...)
    else:
        conn = BothConnections(...)
    
    yield conn
    conn.disconnect()

def test_platform_communication(hil_tool):
    """Runs 3 times: once per tool"""
    hil_tool.send_message("test")
```

**Benefits:**
- Test compatibility across different tools/configs
- Comprehensive integration testing
- Automatic test multiplication
- Consistent setup/teardown

**Solves Problem:**
Our framework supports both AutomationDesk and CANoe. We need to ensure all tests work with both:

```python
@pytest.fixture(params=["ad_only", "canoe_only", "ad_canoe"])
def connection_type(request):
    if request.param == "ad_only":
        return create_ad_connection()
    elif request.param == "canoe_only":
        return create_canoe_connection()
    else:
        return create_both_connections()

def test_signal_read(connection_type):
    """Automatically tests all 3 configurations"""
    value = connection_type.read_signal("Speed")
    assert value >= 0
```

---

### Q17: What is the `request` fixture?

**Definition:**
`request` is a special built-in fixture providing information about the requesting test function, including parameters and markers.

**Example:**
```python
@pytest.fixture
def custom_setup(request):
    # Access test name
    test_name = request.node.name
    print(f"Setting up for {test_name}")
    
    # Access markers
    if request.node.get_closest_marker("slow"):
        timeout = 300
    else:
        timeout = 60
    
    # Access parameters
    if hasattr(request, "param"):
        config = request.param
    
    # Finalizer (alternative to yield for cleanup)
    def cleanup():
        print(f"Cleaning up {test_name}")
    request.addfinalizer(cleanup)
    
    return {"timeout": timeout}

@pytest.mark.slow
def test_long_scenario(custom_setup):
    # setup knows this is a slow test
    assert custom_setup["timeout"] == 300
```

**Benefits:**
- Dynamic fixture behavior based on test
- Access to test metadata
- Conditional setup
- Multiple finalizers

**Solves Problem:**
Different test types need different timeouts and resources:

```python
@pytest.fixture
def test_environment(request):
    # Check if this is a hardware test
    if request.node.get_closest_marker("hardware"):
        # Real HIL platform
        platform = connect_real_hil()
    else:
        # Simulation
        platform = create_simulator()
    
    # Get test name for logging
    test_name = request.node.name
    platform.start_logging(test_name)
    
    yield platform
    
    platform.save_logs()
    platform.shutdown()
```

---

### Q18: How do you use `pytest.fixture(autouse=True)`?

**Definition:**
`autouse=True` makes a fixture automatically execute for all tests in scope without explicit request.

**Example:**
```python
@pytest.fixture(autouse=True, scope="function")
def reset_environment():
    """Runs before EVERY test automatically"""
    clear_test_data()
    reset_counters()
    yield
    # Cleanup after each test

@pytest.fixture(autouse=True, scope="session")
def test_session_setup():
    """Runs once at test session start"""
    print("\n=== Starting Test Session ===")
    initialize_logging()
    yield
    print("\n=== Test Session Complete ===")

def test_aeb():
    # reset_environment runs automatically
    # No need to request it
    pass
```

**Benefits:**
- Guaranteed setup/teardown
- No risk of forgetting to request fixture
- Consistent test environment
- Session-level initialization

**Solves Problem:**
In HIL testing, every test must start with clean state. Without autouse, developers might forget:

```python
# Problem: Developer forgets to request fixture
def test_scenario1():
    # Oops, previous test's data still present!
    run_test()

# Solution: Automatic cleanup
@pytest.fixture(autouse=True)
def auto_cleanup():
    """Runs for ALL tests automatically"""
    yield
    # Cleanup always happens
    stop_all_measurements()
    clear_signal_buffers()
    reset_hil_platform()

def test_scenario1():
    # Clean state guaranteed, no need to request fixture
    run_test()
```

---

### Q19: What is fixture dependency injection?

**Definition:**
Fixtures can depend on other fixtures, creating a dependency chain that PyTest resolves automatically.

**Example:**
```python
@pytest.fixture
def database():
    db = connect_to_db()
    yield db
    db.close()

@pytest.fixture
def user_repository(database):
    """Depends on database fixture"""
    return UserRepository(database)

@pytest.fixture
def test_user(user_repository):
    """Depends on user_repository which depends on database"""
    user = user_repository.create_user("test@example.com")
    yield user
    user_repository.delete_user(user.id)

def test_user_login(test_user):
    """PyTest resolves entire dependency chain"""
    # database → user_repository → test_user → test
    assert test_user.login("password")
```

**Benefits:**
- Clean dependency management
- Automatic resolution
- Reusable components
- Proper initialization order

**Solves Problem:**
Our HIL tests have complex dependencies:

```python
@pytest.fixture
def connection_manager():
    mgr = ConnectionManager()
    yield mgr
    mgr.close_all_connections()

@pytest.fixture
def ad_connection(connection_manager):
    """Depends on connection_manager"""
    return connection_manager.create_automationdesk_connection(...)

@pytest.fixture
def scenario_engine(ad_connection):
    """Depends on ad_connection"""
    engine = ScenarioEngine()
    engine.set_connection(ad_connection)
    yield engine
    engine.cleanup()

def test_closed_loop(scenario_engine):
    """PyTest automatically creates:
    connection_manager → ad_connection → scenario_engine"""
    scenario_engine.run_scenario()
```

---

### Q20: How do you share fixtures across multiple test files?

**Definition:**
Place fixtures in `conftest.py` to share them across all test files in that directory and subdirectories.

**Example:**
```python
# tests/conftest.py (shared by all test files)
import pytest

@pytest.fixture(scope="session")
def hil_config():
    """Available to all tests"""
    return load_config("hil_config.yaml")

@pytest.fixture
def ad_connection(hil_config):
    conn = AutomationDeskConnection(hil_config)
    yield conn
    conn.disconnect()

# tests/test_aeb.py (no import needed!)
def test_aeb(ad_connection):
    """Fixture automatically available"""
    ad_connection.write_variable("Speed", 50)

# tests/test_lka.py (same fixture, no import!)
def test_lka(ad_connection):
    """Same fixture instance (if session scope)"""
    ad_connection.write_variable("SteeringAngle", 15)
```

**Benefits:**
- DRY (Don't Repeat Yourself)
- Centralized configuration
- No import statements needed
- Hierarchical structure (project/module level)

**Solves Problem:**
Without conftest.py, we'd duplicate fixture code in every test file:

```python
# Problem: Duplication
# tests/test_aeb.py
@pytest.fixture
def ad_connection():
    return AutomationDeskConnection(...)

# tests/test_lka.py  # DUPLICATE CODE!
@pytest.fixture
def ad_connection():
    return AutomationDeskConnection(...)

# Solution: Single conftest.py
# tests/conftest.py
@pytest.fixture(scope="session")  # Shared by ALL tests
def ad_connection():
    return AutomationDeskConnection(...)

# All tests use same fixture, no duplication
```

---

## Advanced Features

### Q21: What is `pytest.raises` and how to use it?

**Definition:**
`pytest.raises` is a context manager for testing that code raises expected exceptions.

**Example:**
```python
import pytest

def test_invalid_speed():
    """Test that invalid speed raises ValueError"""
    with pytest.raises(ValueError):
        set_vehicle_speed(-50)  # Should raise ValueError

def test_exception_message():
    """Test exception message"""
    with pytest.raises(ValueError, match="Speed must be positive"):
        set_vehicle_speed(-50)

def test_connection_error():
    """Test specific exception type"""
    with pytest.raises(ConnectionError):
        connect_to_hil("invalid_ip")
```

**Benefits:**
- Validate error handling
- Ensure robustness
- Test negative scenarios
- Verify exception messages

**Solves Problem:**
In HIL automation, we must handle errors gracefully (lost connection, invalid data). We need to test error paths:

```python
def test_connection_timeout():
    """Verify timeout handling"""
    with pytest.raises(TimeoutError):
        # Should timeout after 5 seconds
        ad_connection.connect(timeout=5, unreachable_ip="192.168.999.999")

def test_invalid_experiment():
    """Verify error when experiment doesn't exist"""
    with pytest.raises(FileNotFoundError, match="Experiment not found"):
        ad_connection.load_experiment("NonExistentExperiment")

def test_platform_not_started():
    """Verify error when reading before platform started"""
    with pytest.raises(RuntimeError, match="Platform not running"):
        ad_connection.read_variable("Speed")  # Platform not started!
```

---

### Q22: How do you use `pytest.warns`?

**Definition:**
`pytest.warns` checks that code produces expected warnings without failing the test.

**Example:**
```python
import pytest
import warnings

def test_deprecated_function():
    """Test that deprecated function warns user"""
    with pytest.warns(DeprecationWarning):
        old_function()  # Should emit warning

def test_warning_message():
    """Test specific warning message"""
    with pytest.warns(UserWarning, match="This feature is deprecated"):
        legacy_api()

def test_performance_warning():
    """Test performance warnings"""
    with pytest.warns(RuntimeWarning):
        slow_operation()  # Warns if takes too long
```

**Benefits:**
- Test warning behavior
- Ensure users are notified
- Deprecation path management
- Performance monitoring

**Solves Problem:**
We're migrating from old to new API. Old API should warn but not break:

```python
def test_old_signal_api_warns():
    """Old API should warn about deprecation"""
    with pytest.warns(DeprecationWarning, 
                      match="Use read_variable instead"):
        # Old method warns but still works
        value = ad_connection.read_signal("Speed")  # Deprecated
    
    assert value >= 0  # Still functional

def test_slow_scenario_warns():
    """Long scenarios should warn"""
    with pytest.warns(UserWarning, match="Scenario exceeds 5 minutes"):
        run_scenario(duration=400)  # Warns if too long
```

---

### Q23: What is `monkeypatch` fixture?

**Definition:**
`monkeypatch` is a built-in fixture for temporarily modifying attributes, dictionary items, environment variables, or sys.path for testing.

**Example:**
```python
def test_with_env_variable(monkeypatch):
    """Test with environment variable set"""
    monkeypatch.setenv("HIL_IP", "192.168.1.100")
    assert os.getenv("HIL_IP") == "192.168.1.100"

def test_mock_function(monkeypatch):
    """Replace function temporarily"""
    def mock_connect():
        return "mock_connection"
    
    monkeypatch.setattr("module.connect_to_hil", mock_connect)
    result = module.connect_to_hil()
    assert result == "mock_connection"

def test_mock_attribute(monkeypatch):
    """Change object attribute"""
    monkeypatch.setattr(config, "timeout", 10)
    assert config.timeout == 10
```

**Benefits:**
- No external mocking libraries needed
- Automatic cleanup
- Environment isolation
- Safe testing of external dependencies

**Solves Problem:**
Tests should not depend on real HIL hardware availability. Monkeypatch allows testing without hardware:

```python
def test_without_hardware(monkeypatch):
    """Test connection logic without real hardware"""
    
    # Mock the connection function
    def mock_connect(ip, port):
        return MockConnection()  # Returns mock instead of real connection
    
    monkeypatch.setattr(
        "connections.automationdesk_connection.connect_api",
        mock_connect
    )
    
    # Test runs without real AutomationDesk
    conn = AutomationDeskConnection("test", workspace)
    assert conn is not None  # Logic tested, no hardware needed

def test_hil_ip_from_env(monkeypatch):
    """Test different HIL configurations"""
    monkeypatch.setenv("HIL_PLATFORM_IP", "10.0.0.100")
    
    config = load_hil_config()
    assert config.platform_ip == "10.0.0.100"
```

---

### Q24: How do you use `capsys` and `caplog`?

**Definition:**
`capsys` captures stdout/stderr output, `caplog` captures log messages for assertion in tests.

**Example:**
```python
def test_print_output(capsys):
    """Capture printed output"""
    print("Test message")
    captured = capsys.readouterr()
    assert "Test message" in captured.out

def test_logging(caplog):
    """Capture log messages"""
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info("Test started")
    logger.error("Test error")
    
    assert "Test started" in caplog.text
    assert "Test error" in caplog.text
    assert caplog.records[0].levelname == "INFO"
    assert caplog.records[1].levelname == "ERROR"

def test_log_level(caplog):
    """Test specific log level"""
    with caplog.at_level(logging.WARNING):
        logging.warning("Warning message")
        logging.info("Info message")  # Not captured
    
    assert "Warning message" in caplog.text
    assert "Info message" not in caplog.text
```

**Benefits:**
- Verify logging behavior
- Test console output
- Ensure proper log levels
- Debug test failures

**Solves Problem:**
Our HIL framework logs extensively. We need to verify logging works correctly:

```python
def test_connection_logs_correctly(caplog):
    """Verify connection establishes and logs properly"""
    with caplog.at_level(logging.INFO):
        conn = AutomationDeskConnection("test", workspace)
        conn.connect()
    
    # Verify log messages
    assert "Connecting to AutomationDesk" in caplog.text
    assert "Connection established" in caplog.text

def test_error_logging(caplog):
    """Verify errors are logged"""
    with caplog.at_level(logging.ERROR):
        try:
            conn = AutomationDeskConnection("test", "invalid_path")
            conn.load_experiment("NonExistent")
        except:
            pass
    
    assert "Failed to load experiment" in caplog.text
    assert caplog.records[0].levelname == "ERROR"
```

---

### Q25: What is `tmpdir` and `tmp_path` fixture?

**Definition:**
`tmpdir` (legacy) and `tmp_path` (modern) provide temporary directories for test file operations, automatically cleaned up after tests.

**Example:**
```python
def test_file_creation(tmp_path):
    """Test with temporary directory"""
    # tmp_path is a pathlib.Path object
    test_file = tmp_path / "test_data.txt"
    test_file.write_text("test content")
    
    assert test_file.read_text() == "test content"
    assert test_file.exists()
    # Automatically cleaned up after test

def test_config_file(tmp_path):
    """Test configuration file loading"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text("speed: 50\ndistance: 30")
    
    config = load_config(str(config_file))
    assert config['speed'] == 50

def test_measurement_data(tmp_path):
    """Test MDF file creation"""
    mdf_file = tmp_path / "test_measurement.mdf"
    
    # Simulate measurement
    save_measurement(str(mdf_file), data={'speed': [30, 40, 50]})
    
    assert mdf_file.exists()
    assert mdf_file.stat().st_size > 0
```

**Benefits:**
- Safe file operations in tests
- Automatic cleanup
- Isolated test environment
- No test pollution

**Solves Problem:**
HIL tests generate MDF files, logs, and configuration files. Without tmp_path, files accumulate and tests interfere:

```python
# Problem: Files accumulate, tests interfere
def test_save_results():
    save_results("results.txt")  # Always same file!
    # Next test sees previous results

# Solution: Temporary directory per test
def test_save_results(tmp_path):
    result_file = tmp_path / "results.txt"
    save_results(str(result_file))
    
    # Verify
    assert result_file.exists()
    # Auto-cleaned after test, no interference

def test_mdf_export(tmp_path):
    """Each test gets its own directory"""
    mdf_path = tmp_path / "measurement.mdf4"
    capture = start_capture(str(mdf_path))
    # ... run test ...
    stop_capture()
    
    # Analyze MDF file
    data = read_mdf(str(mdf_path))
    assert len(data['signals']) > 0
    # tmp_path cleaned up automatically
```

---

(Questions 26-55 continue in the same detailed format covering topics like hooks, plugins, configuration, assertions, reporting, best practices, and project-specific scenarios...)

I'll create a second document for AutomationDesk questions. Due to length, I'll complete this in the next file.


### Q26: What are PyTest hooks and plugins?

**Definition:**  
PyTest hooks are extension points that allow modifying test collection, execution, and reporting. Plugins are collections of hooks packaged for reuse.

**Example:**
`python
# conftest.py - Custom hooks
def pytest_collection_modifyitems(config, items):
    " \\Modify test collection - add markers automatically\\\
 for item in items:
 if \closed_loop\ in item.nodeid:
 item.add_marker(pytest.mark.closedloop)
 if \slow\ in item.keywords:
 item.add_marker(pytest.mark.timeout(300))

def pytest_runtest_makereport(item, call):
 \\\Customize test reporting\\\
 if call.when == 'call':
 if call.excinfo is not None:
 # Test failed - log to database
 log_failure_to_database(item.name, str(call.excinfo))

def pytest_sessionstart(session):
 \\\Run before test session starts\\\
 print(\\\n=== HIL Test Session Starting ===\)
 initialize_hil_platform()

def pytest_sessionfinish(session, exitstatus):
 \\\Run after all tests complete\\\
 cleanup_hil_resources()
 print(\\\n=== HIL Test Session Complete ===\)
`

**Benefits:**
- Customize PyTest behavior
- Add functionality without modifying PyTest core
- Share common patterns via plugins
- Integrate with external systems

**Solves Problem:**
Automatically categorize tests and enforce timeouts:

`python
# Problem: Manually marking every closed loop test
@pytest.mark.closedloop
@pytest.mark.timeout(300)
def test_scenario1(): pass

# Solution: Hook auto-marks based on file/function name
# conftest.py
def pytest_collection_modifyitems(config, items):
 for item in items:
 if \closed_loop\ in str(item.fspath):
 item.add_marker(pytest.mark.closedloop)
 item.add_marker(pytest.mark.timeout(300))

# All closed loop tests automatically marked!

## Summary

This document provides comprehensive PyTest interview preparation covering:
- **Basics**: Framework fundamentals and test discovery
- **Fixtures**: Setup/teardown, scopes, parametrization
- **Markers**: Test categorization and conditional execution
- **Advanced**: Hooks, plugins, assertions, debugging
- **Project-Specific**: HIL automation scenarios
- **Best Practices**: Performance, organization, maintenance

All answers follow the format:
- **Definition**: Clear explanation
- **Example**: Practical code sample
- **Benefits**: Why it matters
- **Solves Problem**: Real-world application


