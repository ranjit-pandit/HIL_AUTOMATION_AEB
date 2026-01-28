# HIL Automation for AEB (Automatic Emergency Braking) Testing

## Project Overview

This project demonstrates comprehensive Hardware-in-the-Loop (HIL) automation for ADAS (Advanced Driver Assistance Systems) focusing on Automatic Emergency Braking (AEB) functionality. It includes both **Open Loop** and **Closed Loop** testing strategies with dSPACE AutomationDesk integration.

## Table of Contents

- [Architecture](#architecture)
- [Features](#features)
- [Dependencies](#dependencies)
- [Libraries and Frameworks](#libraries-and-frameworks)
- [AutomationDesk Components](#automationdesk-components)
- [Test Framework](#test-framework)
- [Getting Started](#getting-started)
- [Test Execution](#test-execution)

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Test Automation Layer                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   PyTest     │  │  Reporting   │  │   Logger     │          │
│  │  Framework   │  │    Engine    │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                            ↕
┌─────────────────────────────────────────────────────────────────┐
│                  AutomationDesk Layer                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Experiment  │  │   Testbench  │  │  Instrumentation │      │
│  │  Management  │  │   Control    │  │   Variables   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                            ↕
┌─────────────────────────────────────────────────────────────────┐
│                    dSPACE SCALEXIO/Simulator                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Vehicle     │  │   AEB ECU    │  │  Sensor      │          │
│  │  Model       │  │   Model      │  │  Simulation  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

### Open Loop vs Closed Loop Testing

#### Open Loop Testing
- **Description**: Test individual components without feedback
- **Use Case**: Unit testing of AEB algorithms, sensor fusion validation
- **Data Flow**: Predefined input signals → ECU → Recorded outputs
- **Advantages**: Reproducible, fast execution, isolated testing

#### Closed Loop Testing
- **Description**: Complete system test with feedback loops
- **Use Case**: Integration testing, scenario-based validation
- **Data Flow**: Dynamic vehicle model ↔ AEB ECU ↔ Environment model
- **Advantages**: Realistic behavior, complete system validation

## Features

### 1. AEB Functionality Coverage
- Forward Collision Warning (FCW)
- Automatic Emergency Braking activation
- Brake pressure control
- Target detection and tracking
- TTC (Time-to-Collision) calculation
- Scenario-based testing (ISO 22733, Euro NCAP)

### 2. Test Automation Features
- Automated test case execution
- Parameter variation and sweeping
- Real-time signal monitoring
- Automated report generation
- Pass/Fail criteria evaluation
- Data logging and analysis

### 3. Supported Test Scenarios
- Static target detection
- Moving target approach
- Cut-in scenarios
- Pedestrian crossing
- VRU (Vulnerable Road Users) detection
- Night and adverse weather conditions

## Dependencies

### Hardware Requirements
- dSPACE SCALEXIO HIL Simulator
- Real-time processor (e.g., RP5, RP2005)
- I/O boards for CAN, Digital I/O
- FPGA boards (optional for sensor simulation)

### Software Requirements
- dSPACE ControlDesk (version 7.x or higher)
- dSPACE AutomationDesk (version 4.x or higher)
- MATLAB/Simulink (R2020b or higher)
- Python 3.8+
- TargetLink (optional for code generation)

### Network Requirements
- Ethernet connection to HIL simulator
- CAN bus interface
- Optional: FlexRay, Ethernet for ADAS communication

## Libraries and Frameworks

### Python Libraries
```
pytest==7.4.0              # Test framework
pytest-html==3.2.0         # HTML report generation
pytest-timeout==2.1.0      # Test timeout handling
numpy==1.24.3              # Numerical computations
pandas==2.0.3              # Data analysis
matplotlib==3.7.2          # Visualization
pyserial==3.5              # Serial communication
python-can==4.2.2          # CAN bus communication
pyyaml==6.0.1              # Configuration management
jinja2==3.1.2              # Report templating
openpyxl==3.1.2            # Excel report generation
```

### dSPACE Libraries
- dSPACE Python API
- MeasurementDataAccess (MDA) API
- ControlDesk Automation API
- AutomationDesk Experiment API

### Custom Framework Components
- **HILTestBase**: Base class for all HIL tests
- **SignalManager**: Handle real-time signals
- **ScenarioEngine**: Scenario execution and control
- **DataRecorder**: Measurement data recording
- **ReportGenerator**: Test report creation

## AutomationDesk Components

### 1. Experiment Structure
```
AEB_Test_Suite/
├── Experiments/
│   ├── OpenLoop_AEB_StaticTarget.adexp
│   ├── ClosedLoop_AEB_MovingTarget.adexp
│   ├── ClosedLoop_AEB_CutIn.adexp
│   └── ClosedLoop_AEB_Pedestrian.adexp
├── TestBenches/
│   ├── AEB_OpenLoop.sdf
│   └── AEB_ClosedLoop.sdf
└── Configurations/
    ├── SignalMapping.xml
    └── TestParameters.yaml
```

### 2. Key AutomationDesk Features Used

#### Experiment Management
- Automated platform startup and shutdown
- Real-time application loading
- Capture setup and trigger configuration

#### Test Sequencing
- Python-based test sequences
- Variable parameter sweeps
- Conditional test execution
- Pass/Fail evaluation

#### Data Acquisition
- Signal capture configuration
- Trigger-based recording
- MDF4 file generation
- Post-processing scripts

#### Report Generation
- Automated PDF reports
- Custom templates
- Signal plots and statistics
- Test verdict summary

## Test Framework

### Framework Architecture

```python
# Base Test Class Hierarchy
HILTestBase (Abstract)
    ├── OpenLoopTest
    │   └── AEB_OpenLoop_Tests
    └── ClosedLoopTest
        └── AEB_ClosedLoop_Tests
```

### Test Execution Flow

1. **Test Setup**
   - Initialize AutomationDesk connection
   - Load experiment configuration
   - Configure signals and parameters
   - Initialize data recording

2. **Test Execution**
   - Execute test scenario
   - Monitor real-time signals
   - Apply stimuli (open loop) or run simulation (closed loop)
   - Collect measurement data

3. **Test Validation**
   - Evaluate pass/fail criteria
   - Analyze signal behavior
   - Check timing requirements
   - Validate safety constraints

4. **Test Teardown**
   - Save measurement data
   - Generate test report
   - Clean up resources
   - Archive results

### Test Case Example Structure

```python
@pytest.mark.openloop
class TestAEB_StaticTarget:
    def test_target_detection_range_10m(self):
        # Test if AEB detects static target at 10m
        
    def test_brake_activation_threshold(self):
        # Test brake activation timing
        
    def test_brake_pressure_profile(self):
        # Validate brake pressure ramp-up
```

## Getting Started

### Installation

1. **Clone the repository**
```bash
git clone <repository_url>
cd HIL_AUTOMATION_AEB
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure dSPACE environment**
- Update `config/hil_config.yaml` with your HIL system details
- Configure AutomationDesk connection settings
- Map signal names to your application

4. **Verify Installation**
```bash
python -m pytest tests/ --collect-only
```

### Configuration

Edit `config/hil_config.yaml`:
```yaml
hil_system:
  host: "192.168.1.100"
  port: 2036
  platform: "SCALEXIO"
  
automationdesk:
  workspace: "C:/dSPACE/AEB_Tests"
  experiment_path: "./automation_desk/experiments"
  
test_parameters:
  vehicle_speed_range: [30, 80]  # km/h
  target_distance_range: [5, 50]  # meters
  ttc_threshold: 2.5  # seconds
```

## Test Execution

### Run All Tests
```bash
pytest tests/ -v --html=results/report.html
```

### Run Open Loop Tests Only
```bash
pytest tests/test_open_loop_aeb.py -v
```

### Run Closed Loop Tests Only
```bash
pytest tests/test_closed_loop_aeb.py -v
```

### Run Specific Test Scenario
```bash
pytest tests/test_closed_loop_aeb.py::TestAEB_CutIn::test_cut_in_left_50kph -v
```

### Generate Detailed Report
```bash
pytest tests/ -v --html=results/report.html --self-contained-html --junitxml=results/junit.xml
```

## Project Structure

```
HIL_AUTOMATION_AEB/
├── src/                          # Source code
│   ├── framework/                # Test framework core
│   │   ├── hil_test_base.py
│   │   ├── signal_manager.py
│   │   └── scenario_engine.py
│   ├── utils/                    # Utility modules
│   │   ├── data_recorder.py
│   │   ├── report_generator.py
│   │   └── config_loader.py
│   └── models/                   # Data models
│       └── test_case_model.py
├── tests/                        # Test cases
│   ├── test_open_loop_aeb.py
│   ├── test_closed_loop_aeb.py
│   └── conftest.py
├── config/                       # Configuration files
│   ├── hil_config.yaml
│   ├── signal_mapping.yaml
│   └── test_scenarios.yaml
├── automation_desk/              # AutomationDesk experiments
│   ├── experiments/
│   ├── testbenches/
│   └── scripts/
├── docs/                         # Documentation
│   ├── architecture.md
│   ├── interview_guide.md
│   └── test_specifications.md
├── lib/                          # External libraries
├── results/                      # Test results
└── requirements.txt              # Python dependencies
```

## License

Internal use only - Interview preparation project

## Author

**Ranjit Pandit**  
HIL Automation Engineer

