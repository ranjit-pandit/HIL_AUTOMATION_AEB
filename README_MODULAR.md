# HIL Automation - Modular Architecture (Refactored)

## Overview

This is a **modular, production-ready HIL automation framework** for AEB (Automatic Emergency Braking) testing with **closed loop execution only**. The architecture features independent connection classes for dSPACE AutomationDesk and Vector CANoe, enabling parallel test execution with complete isolation.

## Key Features

✅ **Modular Connection Classes** - Reusable, independent instances  
✅ **Multi-Instance Support** - Parallel test execution  
✅ **Closed Loop Only** - Focused on system-level validation  
✅ **Thread-Safe** - Safe for concurrent operations  
✅ **GitLab CI/CD** - Automated pipeline integration  
✅ **Simple & Clean** - Easy to understand and extend

---

## Architecture Modules

```
┌────────────────────────────────────────────────────────┐
│  Module 1: Test Framework (Python/PyTest)             │
│  - ClosedLoopTestBase                                  │
│  - ScenarioEngine                                      │
└──────────────┬─────────────────────────────────────────┘
               │
┌──────────────┴─────────────────────────────────────────┐
│  Module 2: Connection Layer                            │
│  - AutomationDeskConnection                            │
│  - CANoeConnection                                      │
│  - ConnectionManager (multi-instance)                  │
└──────────┬───────────────────┬─────────────────────────┘
           │                   │
┌──────────┴──────────┐  ┌────┴──────────────┐
│  Module 3: dSPACE   │  │  Module 4: Vector │
│  AutomationDesk     │  │  CANoe            │
└─────────────────────┘  └───────────────────┘
           │                   │
           └─────────┬─────────┘
                     ↓
         ┌─────────────────────┐
         │  Module 5: GitLab   │
         │  CI/CD Pipeline     │
         └─────────────────────┘
```

---

## Quick Start

### Installation

```bash
# Navigate to project
cd J:\Projects\HIL_AUTOMATION_AEB

# Install dependencies
pip install -r requirements.txt
```

### Run Simple Test

```bash
# Run the simple AEB test example
python tests/simple_aeb_test.py
```

### Run with PyTest

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/simple_aeb_test.py -v
```

---

## Module 1: Test Framework

### `ClosedLoopTestBase`

Base class for all closed loop tests. Provides structured test lifecycle.

**Location:** `src/framework/closedloop_test_base.py`

**Usage:**
```python
from framework.closedloop_test_base import ClosedLoopTestBase, TestResult

class MyTest(ClosedLoopTestBase):
    def get_experiment_name(self) -> str:
        return "AEB_Test"
    
    def get_scenario_parameters(self):
        return {'vehicle': {...}, 'target': {...}}
    
    def execute_scenario(self):
        # Your test logic here
        pass
    
    def validate_results(self) -> TestResult:
        # Validation logic
        return TestResult.PASS
```

### `ScenarioEngine`

Simulates vehicle dynamics, sensor data, and TTC calculation.

**Location:** `src/framework/scenario_engine.py`

**Usage:**
```python
engine = ScenarioEngine(config={})
engine.initialize_scenario("Test1", params)
sensor_data = engine.update(brake_pressure=50.0)
distance = engine.get_relative_distance()
ttc = engine.calculate_ttc()
```

---

## Module 2: Connection Layer

### `AutomationDeskConnection`

Modular connection class for dSPACE AutomationDesk.

**Location:** `src/connections/automationdesk_connection.py`

**Features:**
- Independent connection instances
- Experiment management
- Platform lifecycle control
- Variable read/write
- Data capture control
- Thread-safe operations

**Usage:**
```python
from connections import AutomationDeskConnection

# Create connection
conn = AutomationDeskConnection(
    instance_name="Test1",
    workspace_path="C:/dSPACE/Workspace"
)

# Connect and setup
conn.connect()
conn.load_experiment("AEB_Test")
conn.start_platform()

# Read/write variables
conn.write_variable("VehicleSpeed", 50.0)
value = conn.read_variable("AEB_BrakeRequest")

# Data capture
conn.start_capture()
# ... test execution ...
conn.stop_capture()

# Cleanup
conn.stop_platform()
conn.disconnect()
```

### `CANoeConnection`

Modular connection class for Vector CANoe.

**Location:** `src/connections/canoe_connection.py`

**Features:**
- Independent connection instances
- Measurement control
- CAN signal read/write
- System variables
- Thread-safe operations

**Usage:**
```python
from connections import CANoeConnection

# Create connection
conn = CANoeConnection(
    instance_name="Test1",
    configuration_path="C:/CANoe/Config.cfg"
)

# Connect and setup
conn.connect()
conn.load_configuration()
conn.start_measurement()

# Read/write CAN signals
conn.write_can_signal("VehicleData", "Speed", 50.0)
value = conn.read_can_signal("AEB_Status", "Active")

# System variables
conn.write_system_variable("TestVars", "TestSpeed", 50.0)

# Cleanup
conn.stop_measurement()
conn.disconnect()
```

### `ConnectionManager`

Centralized manager for multiple connection instances.

**Location:** `src/connections/connection_manager.py`

**Features:**
- Singleton pattern
- Multiple independent instances
- Thread-safe registry
- Automatic cleanup

**Usage:**
```python
from connections import get_connection_manager

# Get manager (singleton)
mgr = get_connection_manager()

# Create connections
ad_conn = mgr.create_automationdesk_connection(
    "Test1", workspace_path
)
canoe_conn = mgr.create_canoe_connection(
    "Test1", config_path
)

# Get existing connections
ad_conn = mgr.get_automationdesk_connection("Test1")

# Close specific connection
mgr.close_automationdesk_connection("Test1")

# Close all connections
mgr.close_all_connections()

# Get status
status = mgr.get_all_statuses()
```

---

## Module 3 & 4: Tool Integration

### Multi-Instance Support

**Why?** Enable parallel test execution with complete isolation.

**Example:**
```python
# Test 1 - Uses its own connections
test1 = SimpleAEBTest()
test1.setup()  # Creates "Test1_AD" and "Test1_CANoe"
test1.execute_scenario()

# Test 2 - Parallel execution, independent connections
test2 = AnotherTest()
test2.setup()  # Creates "Test2_AD" and "Test2_CANoe"
test2.execute_scenario()

# No interference between tests!
```

---

## Module 5: GitLab CI/CD

### Pipeline Configuration

**Location:** `ci-cd/.gitlab-ci.yml`

**Stages:**
1. **Build** - Compile Simulink models
2. **Deploy** - Deploy to HIL platform
3. **Test** - Execute automated tests
4. **Report** - Generate reports and notifications

**Usage:**
```bash
# Triggered automatically on commit to main/develop
git push origin main

# Manual trigger
# GitLab UI → CI/CD → Pipelines → Run Pipeline

# Scheduled nightly tests
# GitLab UI → CI/CD → Schedules → Create Schedule
```

---

## Project Structure

```
HIL_AUTOMATION_AEB/
├── src/
│   ├── connections/                # Module 2: Connection Layer
│   │   ├── __init__.py
│   │   ├── automationdesk_connection.py
│   │   ├── canoe_connection.py
│   │   └── connection_manager.py
│   │
│   └── framework/                  # Module 1: Test Framework
│       ├── closedloop_test_base.py
│       └── scenario_engine.py
│
├── tests/                          # Test implementations
│   └── simple_aeb_test.py         # Complete working example
│
├── ci-cd/                          # Module 5: CI/CD
│   └── .gitlab-ci.yml             # GitLab pipeline
│
├── docs/                           # Documentation
│   ├── PROJECT_FLOW.md            # Module-wise flow diagram
│   └── QUICKSTART.md              # Quick reference
│
├── config/                         # Configuration
│   └── hil_config.yaml
│
├── requirements.txt                # Python dependencies
└── README_MODULAR.md              # This file
```

---

## Simple Example: AEB Test

File: `tests/simple_aeb_test.py`

This complete example demonstrates:
- ✅ Using connection classes
- ✅ Closed loop scenario execution
- ✅ AutomationDesk + CANoe integration
- ✅ Validation criteria
- ✅ Clean lifecycle management

**Scenario:** Vehicle at 50 km/h approaching static target at 30m

**Expected:** AEB activates and prevents collision

**Run:**
```bash
python tests/simple_aeb_test.py
```

**Output:**
```
INFO - Setting up test: SimpleAEB_50kph_StaticTarget
INFO - Starting simulation: 50.0 km/h, target at 30.0m
INFO - AEB activated at t=1.23s, TTC=2.15s
INFO - Vehicle has stopped
INFO - Results:
INFO -   - Brake activated: True
INFO -   - Collision occurred: False
INFO -   - Final distance: 2.34m
INFO - ✓ PASS: AEB brake activated
INFO - ✓ PASS: Collision avoided
INFO - ✓ PASS: Final distance 2.34m > 0.5m
INFO - TEST VERDICT: PASS
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [PROJECT_FLOW.md](docs/PROJECT_FLOW.md) | Complete module-wise flow diagram |
| [QUICKSTART.md](docs/QUICKSTART.md) | Quick reference guide |
| [.gitlab-ci.yml](ci-cd/.gitlab-ci.yml) | CI/CD pipeline configuration |

---

## Key Differences from Previous Version

### What Changed?

1. **Removed Open Loop** - Focus on closed loop only
2. **Modular Connections** - Separate connection classes
3. **Multi-Instance** - Support for parallel execution
4. **Simplified** - Cleaner, easier to understand
5. **CANoe Integration** - Added Vector CANoe support

### Migration from Old Version

If upgrading from the previous version:

**Old:**
```python
from framework.hil_test_base import OpenLoopTest
class MyTest(OpenLoopTest):
    ...
```

**New:**
```python
from framework.closedloop_test_base import ClosedLoopTestBase
class MyTest(ClosedLoopTestBase):
    def get_experiment_name(self):
        return "MyExperiment"
    ...
```

---

## Benefits

### 1. Modularity
Each component (connection, framework, test) is independent and reusable.

### 2. Scalability
Multiple test instances can run in parallel without interference.

### 3. Maintainability
Clear separation of concerns makes code easier to maintain.

### 4. Extensibility
Easy to add new tools (e.g., ETAS INCA) by creating new connection classes.

### 5. CI/CD Ready
Built-in GitLab CI/CD integration for automated testing.

---

## FAQ

**Q: Can I run multiple tests in parallel?**  
A: Yes! Each test creates its own connection instances via ConnectionManager.

**Q: Do I need both AutomationDesk and CANoe?**  
A: No. Set `use_canoe=False` in test initialization if CANoe is not needed.

**Q: How do I add a new test?**  
A: Extend `ClosedLoopTestBase` and implement the abstract methods. See `simple_aeb_test.py`.

**Q: Where are test results stored?**  
A: `results/` directory. MDF files, logs, and HTML reports.

**Q: Can I use this with other HIL platforms?**  
A: Yes. Create a new connection class following the same pattern.

---

## Next Steps

1. ✅ Review `tests/simple_aeb_test.py` - Complete working example
2. ✅ Read `docs/PROJECT_FLOW.md` - Understand module interactions
3. ✅ Check `ci-cd/.gitlab-ci.yml` - CI/CD configuration
4. ✅ Run `python tests/simple_aeb_test.py` - Execute example
5. ✅ Create your own test by extending `ClosedLoopTestBase`

---

## Support

For questions or issues:
- Review documentation in `docs/`
- Check example in `tests/simple_aeb_test.py`
- Review connection class implementations

---

## License

Internal use - HIL Automation Project

---

**Version:** 2.0 (Modular Architecture)  
**Last Updated:** 2026-01-28  
**Author:** Ranjit Pandit

