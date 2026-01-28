"""
Base Test Framework for HIL Automation
Provides abstract base class for all HIL tests with common functionality
"""

from abc import ABC, abstractmethod
import time
import logging
from typing import Dict, Any, Optional, List
from enum import Enum
import yaml
from pathlib import Path


class TestMode(Enum):
    """Test execution modes"""
    OPEN_LOOP = "open_loop"
    CLOSED_LOOP = "closed_loop"


class TestResult(Enum):
    """Test result status"""
    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"


class HILTestBase(ABC):
    """
    Abstract base class for all HIL tests
    
    Provides common functionality for:
    - Test setup and teardown
    - Signal management
    - Data recording
    - Result validation
    - Report generation
    """
    
    def __init__(self, config_path: str = "config/hil_config.yaml"):
        """
        Initialize HIL test base
        
        Args:
            config_path: Path to HIL configuration file
        """
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        self.test_mode = None
        self.test_name = self.__class__.__name__
        self.test_result = TestResult.SKIPPED
        self.test_data = {}
        self.signals = {}
        self.start_time = None
        self.end_time = None
        
        # AutomationDesk related
        self.automation_desk = None
        self.experiment = None
        self.platform = None
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
            
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        log_config = self.config.get('test_config', {}).get('logging', {})
        log_level = log_config.get('level', 'INFO')
        
        logger = logging.getLogger(self.test_name)
        logger.setLevel(getattr(logging, log_level))
        
        # Console handler
        if log_config.get('console_output', True):
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.DEBUG)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
        
        # File handler
        if log_config.get('file_output', True):
            log_dir = Path(log_config.get('log_directory', './results/logs'))
            log_dir.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(
                log_dir / f"{self.test_name}_{time.strftime('%Y%m%d_%H%M%S')}.log"
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger
    
    @abstractmethod
    def setup(self):
        """
        Test setup - must be implemented by subclasses
        
        Typical setup includes:
        - Initialize AutomationDesk connection
        - Load experiment
        - Configure signals
        - Start platform
        """
        pass
    
    @abstractmethod
    def execute(self):
        """
        Test execution - must be implemented by subclasses
        
        Typical execution includes:
        - Apply test stimuli
        - Run scenario
        - Monitor signals
        - Collect data
        """
        pass
    
    @abstractmethod
    def validate(self) -> TestResult:
        """
        Test validation - must be implemented by subclasses
        
        Returns:
            TestResult: PASS, FAIL, ERROR, or SKIPPED
        """
        pass
    
    @abstractmethod
    def teardown(self):
        """
        Test teardown - must be implemented by subclasses
        
        Typical teardown includes:
        - Stop platform
        - Save measurement data
        - Close connections
        - Generate reports
        """
        pass
    
    def run(self) -> TestResult:
        """
        Main test execution method
        
        Returns:
            TestResult: Final test result
        """
        try:
            self.logger.info(f"Starting test: {self.test_name}")
            self.start_time = time.time()
            
            # Setup phase
            self.logger.info("Executing setup phase...")
            self.setup()
            
            # Execution phase
            self.logger.info("Executing test phase...")
            self.execute()
            
            # Validation phase
            self.logger.info("Executing validation phase...")
            self.test_result = self.validate()
            
        except Exception as e:
            self.logger.error(f"Test execution failed: {str(e)}", exc_info=True)
            self.test_result = TestResult.ERROR
            
        finally:
            # Teardown phase (always execute)
            self.logger.info("Executing teardown phase...")
            try:
                self.teardown()
            except Exception as e:
                self.logger.error(f"Teardown failed: {str(e)}", exc_info=True)
            
            self.end_time = time.time()
            duration = self.end_time - self.start_time
            
            self.logger.info(
                f"Test completed: {self.test_name} - "
                f"Result: {self.test_result.value} - "
                f"Duration: {duration:.2f}s"
            )
        
        return self.test_result
    
    def get_signal_value(self, signal_name: str) -> Any:
        """
        Get current value of a signal
        
        Args:
            signal_name: Name of the signal
            
        Returns:
            Current signal value
        """
        if signal_name not in self.signals:
            self.logger.warning(f"Signal not found: {signal_name}")
            return None
        return self.signals[signal_name]
    
    def set_signal_value(self, signal_name: str, value: Any):
        """
        Set value of a signal
        
        Args:
            signal_name: Name of the signal
            value: Value to set
        """
        self.signals[signal_name] = value
        self.logger.debug(f"Signal set: {signal_name} = {value}")
    
    def wait_for_condition(
        self, 
        condition_func, 
        timeout: float = 5.0, 
        poll_interval: float = 0.01
    ) -> bool:
        """
        Wait for a condition to become true
        
        Args:
            condition_func: Function that returns boolean
            timeout: Maximum wait time in seconds
            poll_interval: Polling interval in seconds
            
        Returns:
            True if condition met, False if timeout
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            if condition_func():
                return True
            time.sleep(poll_interval)
        return False
    
    def record_metric(self, metric_name: str, value: Any):
        """
        Record a test metric
        
        Args:
            metric_name: Name of the metric
            value: Metric value
        """
        if 'metrics' not in self.test_data:
            self.test_data['metrics'] = {}
        self.test_data['metrics'][metric_name] = value
        self.logger.debug(f"Metric recorded: {metric_name} = {value}")
    
    def check_pass_fail_criteria(
        self, 
        criteria_name: str, 
        actual_value: float,
        expected_value: float = None,
        tolerance: float = 0.0,
        condition: str = "equals"
    ) -> bool:
        """
        Check pass/fail criteria
        
        Args:
            criteria_name: Name of the criteria
            actual_value: Actual measured value
            expected_value: Expected value (if applicable)
            tolerance: Acceptable tolerance
            condition: Comparison condition (equals, greater, less, range)
            
        Returns:
            True if criteria passed, False otherwise
        """
        result = False
        
        if condition == "equals":
            result = abs(actual_value - expected_value) <= tolerance
        elif condition == "greater":
            result = actual_value > expected_value
        elif condition == "less":
            result = actual_value < expected_value
        elif condition == "range":
            # expected_value should be tuple (min, max)
            result = expected_value[0] <= actual_value <= expected_value[1]
        
        self.logger.info(
            f"Criteria check: {criteria_name} - "
            f"Actual: {actual_value} - "
            f"Expected: {expected_value} - "
            f"Result: {'PASS' if result else 'FAIL'}"
        )
        
        self.record_metric(f"{criteria_name}_result", "PASS" if result else "FAIL")
        return result


class OpenLoopTest(HILTestBase):
    """
    Base class for Open Loop tests
    
    Open loop tests apply predefined stimuli and record responses
    without feedback control
    """
    
    def __init__(self, config_path: str = "config/hil_config.yaml"):
        super().__init__(config_path)
        self.test_mode = TestMode.OPEN_LOOP
        self.stimulus_data = {}
        
    def apply_stimulus(self, signal_name: str, stimulus_profile: List[tuple]):
        """
        Apply stimulus signal profile
        
        Args:
            signal_name: Name of signal to stimulate
            stimulus_profile: List of (time, value) tuples
        """
        self.logger.info(f"Applying stimulus to {signal_name}")
        for timestamp, value in stimulus_profile:
            time.sleep(timestamp)
            self.set_signal_value(signal_name, value)
            self.stimulus_data[timestamp] = {signal_name: value}


class ClosedLoopTest(HILTestBase):
    """
    Base class for Closed Loop tests
    
    Closed loop tests run complete system simulation with
    feedback control and dynamic interaction
    """
    
    def __init__(self, config_path: str = "config/hil_config.yaml"):
        super().__init__(config_path)
        self.test_mode = TestMode.CLOSED_LOOP
        self.scenario_name = None
        self.simulation_time = 0.0
        
    def run_scenario(self, scenario_name: str, duration: float):
        """
        Run a closed loop scenario
        
        Args:
            scenario_name: Name of the scenario to run
            duration: Simulation duration in seconds
        """
        self.scenario_name = scenario_name
        self.logger.info(f"Running scenario: {scenario_name} for {duration}s")
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.simulation_time = time.time() - start_time
            # Scenario execution happens in subclass
            time.sleep(0.001)  # 1ms cycle time
