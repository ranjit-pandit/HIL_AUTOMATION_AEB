# AutomationDesk Integration Guide

## Overview

This guide explains how to integrate the Python test framework with dSPACE AutomationDesk for HIL automation.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│             Python Test Framework (PyTest)                  │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │  Test      │→ │  Signal    │→ │  Scenario  │            │
│  │  Classes   │  │  Manager   │  │  Engine    │            │
│  └────────────┘  └────────────┘  └────────────┘            │
└──────────────────────┬──────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│          AutomationDesk Python API                          │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │ Experiment │  │ Variables  │  │  Capture   │            │
│  │    API     │  │    API     │  │    API     │            │
│  └────────────┘  └────────────┘  └────────────┘            │
└──────────────────────┬──────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│              dSPACE SCALEXIO Platform                       │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │  Real-Time │  │   I/O      │  │    CAN     │            │
│  │  Processor │  │  Boards    │  │   Boards   │            │
│  └────────────┘  └────────────┘  └────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## AutomationDesk Components

### 1. Experiment Structure

An AutomationDesk experiment (`.adexp`) consists of:

- **Test Sequences**: Python or graphical test sequences
- **Test Bench Configuration**: Reference to SDF/RTX models
- **Signal Mapping**: Mapping between test variables and model signals
- **Capture Configuration**: Data acquisition settings
- **Test Parameters**: Configurable test parameters

### 2. Creating an Experiment

#### Step 1: Create New Experiment

1. Open AutomationDesk
2. File → New → Experiment
3. Name: `AEB_OpenLoop_StaticTarget`
4. Select platform: SCALEXIO

#### Step 2: Add Test bench

1. Right-click Experiment → Add Test Bench
2. Browse to your `.sdf` file (created in ControlDesk)
3. Example: `AEB_TestBench.sdf`

#### Step 3: Configure Variables

Add variables in the Variables section:

**Input Variables (Stimuli):**
```
Variable Name              | Model Path                           | Type
--------------------------|--------------------------------------|--------
VehicleSpeed              | Model Root/Vehicle/Speed             | Double
RadarTargetDistance       | Model Root/Sensors/Radar/Distance    | Double
RadarTargetVelocity       | Model Root/Sensors/Radar/Velocity    | Double
CameraObjectDetected      | Model Root/Sensors/Camera/Detected   | Boolean
```

**Output Variables (Monitoring):**
```
Variable Name              | Model Path                           | Type
--------------------------|--------------------------------------|--------
AEB_WarningActive         | Model Root/AEB_ECU/WarningActive     | Boolean
AEB_BrakeRequest          | Model Root/AEB_ECU/BrakeRequest      | Boolean
AEB_BrakePressure         | Model Root/AEB_ECU/BrakePressure     | Double
AEB_SystemStatus          | Model Root/AEB_ECU/SystemStatus      | Integer
TTC_Calculated            | Model Root/AEB_ECU/TTC               | Double
```

### 3. Python Test Sequence in AutomationDesk

AutomationDesk supports Python scripting. Here's an example:

```python
# AutomationDesk Python Test Sequence Example
# File: AEB_StaticTarget_Test.py

import time

# Test Configuration
VEHICLE_SPEED = 50.0  # km/h
TARGET_DISTANCE = 10.0  # meters
TEST_DURATION = 5.0  # seconds

def test_static_target_detection():
    """Test: Static target detection at 10m"""
    
    # Set initial conditions
    Variables.VehicleSpeed.Value = VEHICLE_SPEED
    Variables.RadarTargetDistance.Value = TARGET_DISTANCE
    Variables.RadarTargetVelocity.Value = 0.0
    Variables.CameraObjectDetected.Value = True
    
    # Wait for system to process
    time.sleep(0.5)
    
    # Check if target is detected and AEB reacts
    aeb_status = Variables.AEB_SystemStatus.Value
    ttc = Variables.TTC_Calculated.Value
    
    # Log results
    TestLog.Info(f"AEB Status: {aeb_status}")
    TestLog.Info(f"TTC: {ttc} seconds")
    
    # Validation
    if aeb_status == 1:
        TestResult.Pass("Target detected successfully")
    else:
        TestResult.Fail("Target not detected")

# Run test
test_static_target_detection()
```

### 4. Capture Configuration

Configure data acquisition:

1. Right-click Experiment → Add Capture
2. Select signals to capture:
   - All AEB ECU outputs
   - Vehicle speed
   - Radar measurements
   
3. Configure trigger:
   - **Trigger Type**: Start of Test
   - **Pre-trigger**: 1.0 seconds
   - **Post-trigger**: 5.0 seconds
   
4. Configure recording:
   - **Format**: MDF4
   - **Decimation**: 1 (capture every sample)
   - **File location**: `./results/measurements/`

### 5. Integration with Python PyTest Framework

Create a Python wrapper to control AutomationDesk from PyTest:

```python
# File: src/utils/automationdesk_interface.py

import os
import sys

# Add AutomationDesk Python API to path
ad_api_path = r"C:\Program Files\dSPACE\AutomationDesk 4.8\Python"
sys.path.append(ad_api_path)

import dspace.automationdesk as ad

class AutomationDeskInterface:
    """Interface to AutomationDesk"""
    
    def __init__(self, workspace_path):
        self.workspace_path = workspace_path
        self.application = None
        self.experiment = None
        self.platform = None
        
    def connect(self):
        """Connect to AutomationDesk"""
        self.application = ad.Application()
        self.application.Show()
        
    def load_experiment(self, experiment_name):
        """Load an experiment"""
        exp_path = os.path.join(
            self.workspace_path, 
            f"{experiment_name}.adexp"
        )
        self.experiment = self.application.OpenExperiment(exp_path)
        return self.experiment
        
    def start_platform(self):
        """Start HIL platform"""
        if self.experiment:
            self.platform = self.experiment.Platform
            self.platform.Start()
            return self.platform
            
    def stop_platform(self):
        """Stop HIL platform"""
        if self.platform:
            self.platform.Stop()
            
    def get_variable(self, variable_name):
        """Get variable object"""
        if self.experiment:
            return self.experiment.Variables[variable_name]
        return None
        
    def read_variable(self, variable_name):
        """Read variable value"""
        var = self.get_variable(variable_name)
        if var:
            return var.Value
        return None
        
    def write_variable(self, variable_name, value):
        """Write variable value"""
        var = self.get_variable(variable_name)
        if var:
            var.Value = value
            
    def start_capture(self):
        """Start data capture"""
        if self.experiment:
            self.experiment.Capture.Start()
            
    def stop_capture(self):
        """Stop data capture"""
        if self.experiment:
            self.experiment.Capture.Stop()
            
    def run_test_sequence(self, sequence_name):
        """Run a test sequence"""
        if self.experiment:
            sequence = self.experiment.TestSequences[sequence_name]
            result = sequence.Run()
            return result
```

### 6. Using AutomationDesk Interface in Tests

```python
# File: tests/test_with_automationdesk.py

from src.utils.automationdesk_interface import AutomationDeskInterface

class TestAEB_WithAutomationDesk:
    
    def setup_class(self):
        """Setup AutomationDesk connection"""
        self.ad = AutomationDeskInterface(
            workspace_path="C:/dSPACE/AEB_Tests"
        )
        self.ad.connect()
        self.ad.load_experiment("AEB_OpenLoop_StaticTarget")
        self.ad.start_platform()
        
    def teardown_class(self):
        """Cleanup"""
        self.ad.stop_platform()
        
    def test_static_target(self):
        """Test with AutomationDesk"""
        # Start capture
        self.ad.start_capture()
        
        # Set stimuli
        self.ad.write_variable("VehicleSpeed", 50.0)
        self.ad.write_variable("RadarTargetDistance", 10.0)
        self.ad.write_variable("RadarTargetVelocity", 0.0)
        
        # Wait and read response
        import time
        time.sleep(1.0)
        
        aeb_status = self.ad.read_variable("AEB_SystemStatus")
        
        # Stop capture
        self.ad.stop_capture()
        
        # Validate
        assert aeb_status == 1, "AEB should be active"
```

## AutomationDesk Best Practices

### 1. Experiment Organization

```
Workspace/
├── Experiments/
│   ├── OpenLoop/
│   │   ├── AEB_StaticTarget.adexp
│   │   ├── AEB_Brake_Activation.adexp
│   │   └── AEB_Warning.adexp
│   └── ClosedLoop/
│       ├── AEB_StaticTarget_50kph.adexp
│       ├── AEB_MovingTarget.adexp
│       └── AEB_CutIn.adexp
├── TestBenches/
│   ├── AEB_OpenLoop.sdf
│   └── AEB_ClosedLoop.sdf
├── Results/
│   ├── Measurements/
│   └── Reports/
└── Scripts/
    └── Python/
```

### 2. Variable Naming Conventions

- Use descriptive names: `RadarTargetDistance` not `RTD`
- Group by component: `AEB_BrakePressure`, `AEB_SystemStatus`
- Use units in description: "Vehicle Speed [km/h]"

### 3. Capture Strategy

**For Open Loop:**
- Short captures (1-5 seconds)
- High sampling rate (1 kHz)
- Triggered by test start

**For Closed Loop:**
- Longer captures (10-30 seconds)
- Moderate sampling rate (100-1000 Hz)
- Triggered by scenario start

### 4. Test Reporting

AutomationDesk generates:
- PDF reports with signal plots
- MDF4 measurement files
- Test verdict (PASS/FAIL)
- Test logs

## Example: Complete Test Flow

### 1. Create Experiment in AutomationDesk

- Add test bench
- Configure variables (20-30 signals for AEB)
- Setup capture
- Create Python test sequence

### 2. Export Configuration

- Export signal mapping to YAML
- Use in Python framework

### 3. Run Tests from PyTest

```bash
pytest tests/test_with_automationdesk.py -v
```

### 4. Results

- MDF files saved to `results/measurements/`
- HTML report from PyTest
- AutomationDesk PDF report

## Troubleshooting

### Common Issues

**Issue**: Cannot connect to AutomationDesk
- **Solution**: Ensure AutomationDesk is installed and Python API path is correct

**Issue**: Variable not found
- **Solution**: Check signal mapping and model path

**Issue**: Platform fails to start
- **Solution**: Check hardware connection, verify RTI build loaded

**Issue**: Capture file not created
- **Solution**: Check file permissions, verify capture configuration

## References

- dSPACE AutomationDesk User Guide
- dSPACE Python API Documentation
- SCALEXIO Platform Manual
