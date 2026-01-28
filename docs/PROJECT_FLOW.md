# Project Flow - Module-wise Architecture

## Overview

This document describes the complete flow of the HIL automation system, broken down by module and tool integration.

---

## System Architecture Modules

```
┌─────────────────────────────────────────────────────────────────┐
│                    MODULE 1: TEST FRAMEWORK                      │
│                     (Python / PyTest)                            │
└───────────────┬─────────────────────────────────────────────────┘
                │ Uses
                ↓
┌─────────────────────────────────────────────────────────────────┐
│               MODULE 2: CONNECTION LAYER                         │
│        (AutomationDesk + CANoe Connections)                      │
└───────────┬──────────────────┬──────────────────────────────────┘
            │                  │
            ↓                  ↓
┌─────────────────────┐  ┌─────────────────────┐
│  MODULE 3:          │  │  MODULE 4:          │
│  dSPACE             │  │  Vector             │
│ AutomationDesk      │  │ CANoe               │
└──────┬──────────────┘  └────────┬────────────┘
       │                          │
       ↓                          ↓
┌─────────────────────┐  ┌─────────────────────┐
│ SCALEXIO Platform   │  │ CAN Network         │
│ (Real-Time HIL)     │  │ Communication       │
└─────────────────────┘  └─────────────────────┘
            │                   │
            └─────────┬─────────┘
                      ↓
            ┌─────────────────────┐
            │  AEB ECU / Model    │
            │  (Under Test)       │
            └─────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────┐
│                MODULE 5: CI/CD PIPELINE                          │
│                    (GitLab CI/CD)                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## Module 1: Test Framework

### Purpose
Orchestrates test execution, manages test lifecycle, and provides test structure.

### Components

**1.1 `ClosedLoopTestBase`** (`src/framework/closedloop_test_base.py`)
- Abstract base class for all closed loop tests
- Manages test lifecycle: setup → execute → validate → teardown
- Integrates with connection layer
- Handles logging and result reporting

**1.2 `ScenarioEngine`** (`src/framework/scenario_engine.py`)
- Simulates vehicle dynamics
- Calculates sensor values (radar, camera)
- Computes TTC (Time-to-Collision)
- Detects collisions

**1.3 Test Implementation** (`tests/simple_aeb_test.py`)
- Concrete test implementations
- Defines scenario parameters
- Implements validation criteria
- Extends `ClosedLoopTestBase`

### Flow

```
1. Test Initialization
   ├─ Create test instance
   ├─ Configure connections (AutomationDesk, CANoe)
   └─ Set scenario parameters

2. Test Execution (test.run())
   ├─ setup()
   │  ├─ Create connection instances
   │  ├─ Load configurations
   │  └─ Start platforms
   │
   ├─ execute_scenario()
   │  ├─ Initialize scenario
   │  ├─ Start data capture
   │  ├─ Run simulation loop
   │  └─ Stop data capture
   │
   ├─ validate_results()
   │  ├─ Check pass/fail criteria
   │  └─ Return TestResult
   │
   └─ teardown()
      ├─ Stop platforms
      ├─ Close connections
      └─ Save results

3. Result Reporting
   └─ Generate test report
```

---

## Module 2: Connection Layer

### Purpose
Provides modular, reusable connection classes for tool integration with support for multiple independent instances.

### Components

**2.1 `AutomationDeskConnection`** (`src/connections/automationdesk_connection.py`)

**Responsibilities:**
- Connect/disconnect to AutomationDesk
- Load experiments
- Start/stop HIL platform
- Read/write variables
- Control data capture

**Key Methods:**
```python
connection = AutomationDeskConnection("Test1", workspace_path)
connection.connect()
connection.load_experiment("AEB_Test")
connection.start_platform()
connection.write_variable("VehicleSpeed", 50.0)
value = connection.read_variable("AEB_BrakeRequest")
connection.start_capture()
connection.stop_capture()
connection.disconnect()
```

**2.2 `CANoeConnection`** (`src/connections/canoe_connection.py`)

**Responsibilities:**
- Connect/disconnect to CANoe
- Load configurations
- Start/stop measurements
- Read/write CAN signals
- Read/write system variables

**Key Methods:**
```python
connection = CANoeConnection("Test1", config_path)
connection.connect()
connection.load_configuration()
connection.start_measurement()
connection.write_can_signal("VehicleData", "Speed", 50.0)
value = connection.read_can_signal("AEB_Status", "Active")
connection.stop_measurement()
connection.disconnect()
```

**2.3 `ConnectionManager`** (`src/connections/connection_manager.py`)

**Responsibilities:**
- Centralized connection management
- Multiple independent instances
- Connection pooling
- Thread-safe operations

**Key Methods:**
```python
mgr = get_connection_manager()

# Create connections
ad_conn = mgr.create_automationdesk_connection("Test1", workspace)
canoe_conn = mgr.create_canoe_connection("Test1", config)

# Get existing connections
ad_conn = mgr.get_automationdesk_connection("Test1")

# Close connections
mgr.close_automationdesk_connection("Test1")
mgr.close_all_connections()

# Get status
status = mgr.get_all_statuses()
```

### Multi-Instance Support

**Why Multiple Instances?**
- Parallel test execution
- Independent test isolation
- Resource optimization

**Example:**
```python
# Test 1 - Instance 1
test1 = SimpleAEBTest()
test1.setup()  # Creates "Test1_AD" and "Test1_CANoe"

# Test 2 - Instance 2 (parallel)
test2 = AnotherTest()
test2.setup()  # Creates "Test2_AD" and "Test2_CANoe"

# Both tests run independently without interference
```

### Flow

```
Test → ConnectionManager → Specific Connection → Tool API → HIL Hardware

Example:
test.write_ad_variable()
  → ConnectionManager.get_automationdesk_connection()
    → AutomationDeskConnection.write_variable()
      → AutomationDesk Python API
        → SCALEXIO Platform
          → Model Variable in Real-Time
```

---

## Module 3: dSPACE AutomationDesk

### Purpose
HIL platform control, experiment management, and data acquisition.

### Integration Points

**3.1 Platform Control**
- Start/stop SCALEXIO platform
- Load real-time applications
- Monitor platform state

**3.2 Variable Access**
- Read/write model variables
- Access instrumentation variables
- Stimulate inputs

**3.3 Data Acquisition**
- Configure capture settings
- Start/stop data recording
- Generate MDF4 files

**3.4 Experiment Management**
- Load experiments (.adexp)
- Configure test benches
- Manage signal mappings

### Flow in Test

```
1. Connection Establishment
   test.setup()
     → ad_connection = ConnectionManager.create_automationdesk_connection()
       → AutomationDeskConnection.connect()
         → Connects to AutomationDesk application

2. Experiment Loading
   ad_connection.load_experiment("AEB_ClosedLoop")
     → Opens .adexp file
     → Loads test bench configuration
     → Caches variable references

3. Platform Start
   ad_connection.start_platform()
     → Starts SCALEXIO real-time processor
     → Loads real-time application
     → Initializes I/O boards

4. Runtime Operations
   Loop:
     ad_connection.write_variable("RadarDistance", 25.0)
       → Updates model input
     
     value = ad_connection.read_variable("AEB_BrakeRequest")
       → Reads model output

5. Data Capture
   ad_connection.start_capture()
     → Begins recording signals to MDF4
   
   [Test execution]
   
   ad_connection.stop_capture()
     → Stops recording, saves MDF4 file

6. Platform Stop
   ad_connection.stop_platform()
     → Stops real-time application
     → Releases hardware resources
```

---

## Module 4: Vector CANoe

### Purpose
CAN network simulation, bus communication, and ECU communication.

### Integration Points

**4.1 Network Simulation**
- Simulate CAN network
- Send/receive CAN messages
- Network node simulations

**4.2 Signal Access**
- Read/write CAN signals
- System variable access
- Database signal access

**4.3 Measurement Control**
- Start/stop measurements
- Configure measurement settings
- Logging control

### Flow in Test

```
1. Connection Establishment
   test.setup()
     → canoe_connection = ConnectionManager.create_canoe_connection()
       → CANoeConnection.connect()
         → Connects to CANoe application

2. Configuration Loading
   canoe_connection.load_configuration("AEB_Test.cfg")
     → Loads CANoe configuration
     → Loads CAN databases
     → Initializes network nodes

3. Measurement Start
   canoe_connection.start_measurement()
     → Starts CANoe measurement
     → Activates CAN communication
     → Enables logging

4. Runtime Operations
   Loop:
     # Send vehicle speed on CAN
     canoe_connection.write_can_signal("VehicleData", "Speed", 50.0)
       → Updates CAN signal
       → Message transmitted on CAN bus
     
     # Read AEB status from CAN
     status = canoe_connection.read_can_signal("AEB_Status", "Active")
       → Reads signal from CAN bus

5. Measurement Stop
   canoe_connection.stop_measurement()
     → Stops CAN communication
     → Saves measurement log
     → Releases CAN hardware
```

### Integration with AutomationDesk

```
┌─────────────────────┐         ┌─────────────────────┐
│  AutomationDesk    │         │      CANoe          │
│                     │         │                     │
│  Model Variables    │─────────│  System Variables   │
│  (Sensor Fusion)    │ Python  │  (Test Inputs)      │
│                     │         │                     │
│  AEB ECU Model      │◄────────│  CAN Network        │
│  (Real-Time)        │  CAN    │  (Simulation)       │
└─────────────────────┘         └─────────────────────┘

Python Framework coordinates both tools in sync
```

---

## Module 5: GitLab CI/CD

### Purpose
Automated test execution in CI/CD pipeline.

### Pipeline Stages

```yaml
stages:
  - build       # Build real-time models
  - deploy      # Deploy to HIL platform
  - test        # Execute tests
  - report      # Generate reports
```

### Flow

```
1. Code Commit
   Developer pushes code to GitLab
     ↓
2. Pipeline Trigger
   GitLab CI/CD runner activates
     ↓
3. Build Stage
   - Compile Simulink models
   - Generate real-time code
   - Build real-time application
     ↓
4. Deploy Stage
   - Load application to SCALEXIO
   - Verify platform readiness
   - Run platform health checks
     ↓
5. Test Stage
   - Execute automated tests
   - Run test suite (pytest)
   - Tests use ConnectionManager
   - Parallel test execution
     ↓
6. Report Stage
   - Collect test results
   - Generate HTML reports
   - Archive MDF files
   - Update test database
     ↓
7. Notification
   - Email/Slack notification
   - Test pass/fail status
   - Link to reports
```

### GitLab CI Configuration

See `ci-cd/gitlab-ci.yml` for full configuration.

---

## Complete End-to-End Flow

### Example: Running Simple AEB Test

```
1. Test Invocation
   $ python tests/simple_aeb_test.py
   
2. Test Initialization
   test = SimpleAEBTest()
   test.run()

3. Setup Phase
   ├─ ConnectionManager creates AutomationDesk connection
   │  ├─ Connects to AutomationDesk application
   │  ├─ Loads "AEB_ClosedLoop_StaticTarget" experiment
   │  └─ Starts SCALEXIO platform
   │
   ├─ ConnectionManager creates CANoe connection
   │  ├─ Connects to CANoe application
   │  ├─ Loads "AEB_Test.cfg" configuration
   │  └─ Starts measurement
   │
   └─ Creates ScenarioEngine instance

4. Execution Phase
   ├─ Initialize scenario (vehicle 50 km/h, target at 30m)
   ├─ Start AutomationDesk capture
   │
   ├─ Simulation Loop (1ms steps):
   │  │
   │  ├─ ScenarioEngine.update()
   │  │  ├─ Update vehicle dynamics
   │  │  ├─ Calculate sensor values
   │  │  └─ Compute TTC
   │  │
   │  ├─ Write sensors to AutomationDesk
   │  │  ├─ VehicleSpeed → Model
   │  │  ├─ RadarDistance → Model
   │  │  └─ CameraDetected → Model
   │  │
   │  ├─ Model executes (real-time on SCALEXIO)
   │  │  ├─ Sensor fusion
   │  │  ├─ AEB algorithm
   │  │  └─ Brake control
   │  │
   │  ├─ Read AEB outputs from AutomationDesk
   │  │  ├─ Model →BrakeRequest
   │  │  └─ Model → BrakePressure
   │  │
   │  ├─ Send/receive CAN signals via CANoe
   │  │  ├─ VehicleSpeed → CAN
   │  │  └─ CAN → AEB_Status
   │  │
   │  ├─ Apply brake to ScenarioEngine
   │  │  └─ Update vehicle deceleration
   │  │
   │  └─ Check stop conditions
   │     ├─ Vehicle stopped?
   │     └─ Collision?
   │
   └─ Stop AutomationDesk capture

5. Validation Phase
   ├─ Check brake activation: ✓
   ├─ Check no collision: ✓
   └─ Check safety margin: ✓
   → Result: PASS

6. Teardown Phase
   ├─ Stop CANoe measurement
   ├─ Close CANoe connection
   ├─ Stop SCALEXIO platform
   ├─ Close AutomationDesk connection
   └─ Save results

7. Report Generation
   ├─ Test verdict: PASS
   ├─ Test duration: 3.2s
   ├─ MDF file saved
   └─ Log file created
```

---

## Data Flow Diagram

```
┌──────────────┐
│ ScenarioEngine│ (Vehicle Dynamics)
└───┬──────────┘
    │ Sensor Data
    ↓
┌───────────────────────────┐
│ AutomationDesk Connection │
│ write_variable()          │
└───┬───────────────────────┘
    │ Python API
    ↓
┌───────────────────────────┐
│ dSPACE AutomationDesk     │
│ (Experiment)              │
└───┬───────────────────────┘
    │ Model Variable
    ↓
┌───────────────────────────┐
│ SCALEXIO Real-Time        │
│ (AEB ECU Model)           │
│                           │
│ Sensor Input → AEB → Out  │
└───┬───────────────────────┘
    │ Model Output
    ↓
┌───────────────────────────┐
│ AutomationDesk Connection │
│ read_variable()           │
└───┬───────────────────────┘
    │ Brake Command
    ↓
┌──────────────┐
│ ScenarioEngine│ (Apply Brake)
└──────────────┘

     ┌─────────────────┐
     │ CANoe Connection│
     │ write/read_     │
     │ can_signal()    │
     └──┬──────────────┘
        │ CAN Signals
        ↓
     ┌─────────────────┐
     │ Vector CANoe    │
     │ (CAN Network)   │
     └─────────────────┘
```

---

## Summary

### Module Responsibilities

| Module | Responsibility | Key Components |
|--------|---------------|----------------|
| 1. Test Framework | Test orchestration | ClosedLoopTestBase, ScenarioEngine |
| 2. Connection Layer | Tool integration | AutomationDesk/CANoe Connections, ConnectionManager |
| 3. AutomationDesk | HIL platform control | Experiment, Platform, Variables, Capture |
| 4. CANoe | CAN communication | Measurement, CAN signals, System variables |
| 5. CI/CD | Automation pipeline | Build, Deploy, Test, Report |

### Benefits of Modular Architecture

- **Separation of Concerns**: Each module has clear responsibility
- **Reusability**: Connection classes used by multiple tests
- **Parallel Execution**: Multiple independent instances
- **Maintainability**: Changes isolated to specific modules
- **Testability**: Each module can be tested independently
- **Scalability**: Easy to add new tools or features

---

**Document Version:** 2.0  
**Last Updated:** 2026-01-26  
**Author:** Ranjit Pandit
