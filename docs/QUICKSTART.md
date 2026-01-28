# Quick Start Guide - HIL Automation for AEB

## Getting Started in 5 Minutes

This guide will help you understand and run the HIL automation framework quickly.

## Prerequisites

- Python 3.8 or higher
- dSPACE AutomationDesk (optional for demo)
- dSPACE SCALEXIO HIL system (optional for real tests)

## Installation

```bash
# 1. Navigate to project directory
cd J:\Projects\HIL_AUTOMATION_AEB

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify installation
pytest --version
```

## Running Tests

### Run All Tests

```bash
pytest tests/ -v
```

### Run Only Open Loop Tests

```bash
pytest tests/test_open_loop_aeb.py -v
```

### Run Only Closed Loop Tests

```bash
pytest tests/test_closed_loop_aeb.py -v
```

### Run Specific Test

```bash
pytest tests/test_open_loop_aeb.py::test_static_target_detection_10m -v
```

### Generate HTML Report

```bash
pytest tests/ -v --html=results/reports/report.html --self-contained-html
```

## Understanding the Framework

### 1. Test Structure

Every test follows this pattern:

```python
class MyTest(OpenLoopTest):  # or ClosedLoopTest
    
    def setup(self):
        # Initialize hardware, signals
        pass
    
    def execute(self):
        # Run test scenario
        pass
    
    def validate(self) -> TestResult:
        # Check pass/fail
        return TestResult.PASS or TestResult.FAIL
    
    def teardown(self):
        # Cleanup
        pass
```

### 2. Creating a New Test

**Step 1:** Create test class

```python
# File: tests/test_my_feature.py

from framework.hil_test_base import OpenLoopTest, TestResult

class TestMyFeature(OpenLoopTest):
    
    def setup(self):
        super().setup()
        # Your setup code
        
    def execute(self):
        # Apply stimuli
        self.signal_manager.write_signal('my_signal', 100.0)
        
    def validate(self) -> TestResult:
        result = self.signal_manager.read_signal('output_signal')
        if result == expected:
            return TestResult.PASS
        return TestResult.FAIL
        
    def teardown(self):
        super().teardown()
```

**Step 2:** Add pytest wrapper

```python
def test_my_feature():
    test = TestMyFeature()
    result = test.run()
    assert result == TestResult.PASS
```

**Step 3:** Run it

```bash
pytest tests/test_my_feature.py -v
```

## Configuration

Edit `config/hil_config.yaml`:

```yaml
hil_system:
  host: "192.168.1.100"  # Your HIL IP address
  port: 2036

automationdesk:
  workspace: "C:/dSPACE/AEB_Tests"  # Your workspace path

test_config:
  logging:
    level: "INFO"  # DEBUG, INFO, WARNING, ERROR
```

## Common Workflows

### Workflow 1: Add New Signal

1. **Update config** (`config/hil_config.yaml`):

```yaml
signals:
  inputs:
    my_new_signal: "Model Root/Path/To/Signal"
```

2. **Use in test**:

```python
self.signal_manager.write_signal('my_new_signal', 42.0)
value = self.signal_manager.read_signal('my_new_signal')
```

### Workflow 2: Add New Scenario

1. **Define scenario params** (`config/test_scenarios.yaml`):

```yaml
my_scenario:
  vehicle:
    initial_speed: 60  # km/h
  target:
    initial_distance: 30  # meters
    initial_speed: 0
```

2. **Use in closed loop test**:

```python
def execute(self):
    params = self.config['scenarios']['my_scenario']
    self.scenario_engine.initialize_scenario('my_scenario', params)
    # Run simulation...
```

### Workflow 3: Parameter Sweep

```python
@pytest.mark.parametrize("speed", [30, 50, 80])
@pytest.mark.parametrize("distance", [10, 20, 30])
def test_sweep(speed, distance):
    # Test runs 9 times with different parameters
    pass
```

## Project Structure Quick Reference

```
HIL_AUTOMATION_AEB/
├── src/framework/          ← Core framework classes
├── tests/                  ← Your test files go here
├── config/                 ← Configuration files
├── automation_desk/        ← AutomationDesk experiments
├── docs/                   ← Documentation
└── results/                ← Test results (auto-generated)
```

## Interview Preparation

For your interview, focus on these key files:

1. **README.md** - Project overview
2. **docs/interview_guide.md** - Q&A preparation
3. **docs/architecture.md** - System architecture
4. **docs/automationdesk_integration.md** - AutoDesk details
5. **src/framework/hil_test_base.py** - Framework design
6. **tests/test_open_loop_aeb.py** - Open loop examples
7. **tests/test_closed_loop_aeb.py** - Closed loop examples

## Key Concepts to Explain

### 1. Open Loop Testing
- Predefined stimuli
- No feedback
- Fast execution
- Component validation

### 2. Closed Loop Testing
- Dynamic simulation
- Complete system
- Realistic scenarios
- Integration validation

### 3. Signal Management
- Centralized signal handling
- Real-time monitoring
- Callbacks and events

### 4. Scenario Engine
- Vehicle dynamics
- Target tracking
- TTC calculation
- Collision detection

## Demo Commands for Interview

```bash
# Show test discovery
pytest tests/ --collect-only

# Run with detailed output
pytest tests/test_open_loop_aeb.py -v -s

# Run specific markers
pytest -m openloop -v

# Generate report
pytest tests/ --html=results/report.html --self-contained-html
```

## Troubleshooting

### Issue: Tests not found

**Solution:**
```bash
# Verify pytest can find tests
pytest --collect-only
# Check Python path
python -c "import sys; print(sys.path)"
```

### Issue: Import errors

**Solution:**
```bash
# Install dependencies
pip install -r requirements.txt
# Add src to PYTHONPATH
set PYTHONPATH=%PYTHONPATH%;J:\Projects\HIL_AUTOMATION_AEB\src
```

### Issue: Configuration not found

**Solution:**
- Ensure running from project root
- Check `config/hil_config.yaml` exists
- Verify paths are absolute

## Next Steps

1. ✅ Review the architecture documentation
2. ✅ Study the interview guide
3. ✅ Understand open vs closed loop
4. ✅ Review test examples
5. ✅ Prepare to discuss your design decisions

## Resources

- **Main README**: [README.md](../README.md)
- **Interview Guide**: [docs/interview_guide.md](interview_guide.md)
- **Architecture**: [docs/architecture.md](architecture.md)
- **AutoDesk Integration**: [docs/automationdesk_integration.md](automationdesk_integration.md)

## Tips for Interview

- Be ready to explain WHY you made certain design choices
- Show code examples from the framework
- Discuss trade-offs (open vs closed loop, speed vs accuracy)
- Mention scalability and maintainability
- Reference industry standards (ISO 22733, Euro NCAP)
- Demonstrate problem-solving (challenges faced)

**Good luck with your interview! 🚀**
