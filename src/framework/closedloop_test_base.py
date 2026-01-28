"""
Refactored Test Framework - Closed Loop Only

Simplified test framework focusing exclusively on closed loop testing with
modular connection classes.
"""

import logging
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from enum import Enum

from connections import get_connection_manager, AutomationDeskConnection, CANoeConnection
from framework.scenario_engine import ScenarioEngine


class TestResult(Enum):
    """Test result status"""
    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    SKIP = "SKIP"


class ClosedLoopTestBase(ABC):
    """
    Base class for closed loop HIL tests
    
    Simplified architecture:
    - Uses connection manager for tool instances
    - Focuses on closed loop scenarios only
    - Integrates AutomationDesk + CANoe
    - Clean lifecycle management
    """
    
    def __init__(
        self,
        test_name: str,
        automationdesk_workspace: str,
        canoe_config: str,
        use_canoe: bool = True
    ):
        """
        Initialize closed loop test
        
        Args:
            test_name: Name of the test
            automationdesk_workspace: Path to AutomationDesk workspace
            canoe_config: Path to CANoe configuration
            use_canoe: Enable CANoe integration
        """
        self.test_name = test_name
        self.automationdesk_workspace = automationdesk_workspace
        self.canoe_config = canoe_config
        self.use_canoe = use_canoe
        
        # Setup logging
        self.logger = logging.getLogger(f"{__name__}.{test_name}")
        
        # Test state
        self.test_result = TestResult.SKIP
        self.test_data = {}
        self.start_time = None
        self.end_time = None
        
        # Tool connections (initialized in setup)
        self.ad_connection: Optional[AutomationDeskConnection] = None
        self.canoe_connection: Optional[CANoeConnection] = None
        
        # Scenario engine
        self.scenario_engine: Optional[ScenarioEngine] = None
        
        # Connection manager
        self.conn_mgr = get_connection_manager()
    
    def setup(self):
        """
        Setup test environment
        
        Default implementation:
        - Creates connection instances
        - Loads configurations
        - Starts platforms/measurements
        
        Override to customize
        """
        self.logger.info(f"Setting up test: {self.test_name}")
        
        # Create AutomationDesk connection
        self.ad_connection = self.conn_mgr.create_automationdesk_connection(
            instance_name=f"{self.test_name}_AD",
            workspace_path=self.automationdesk_workspace,
            auto_connect=True
        )
        
        # Load experiment
        experiment_name = self.get_experiment_name()
        if not self.ad_connection.load_experiment(experiment_name):
            raise RuntimeError(f"Failed to load experiment: {experiment_name}")
        
        # Start platform
        if not self.ad_connection.start_platform():
            raise RuntimeError("Failed to start HIL platform")
        
        # Create CANoe connection if needed
        if self.use_canoe:
            self.canoe_connection = self.conn_mgr.create_canoe_connection(
                instance_name=f"{self.test_name}_CANoe",
                configuration_path=self.canoe_config,
                auto_connect=True
            )
            
            # Load configuration
            if not self.canoe_connection.load_configuration():
                raise RuntimeError("Failed to load CANoe configuration")
            
            # Start measurement
            if not self.canoe_connection.start_measurement():
                raise RuntimeError("Failed to start CANoe measurement")
        
        # Initialize scenario engine
        self.scenario_engine = ScenarioEngine(config={})
        
        self.logger.info("Setup complete")
    
    @abstractmethod
    def get_experiment_name(self) -> str:
        """
        Get AutomationDesk experiment name
        
        Returns:
            Experiment name (without .adexp extension)
        """
        pass
    
    @abstractmethod
    def get_scenario_parameters(self) -> Dict[str, Any]:
        """
        Get scenario parameters for this test
        
        Returns:
            Dictionary with scenario configuration
        """
        pass
    
    @abstractmethod
    def execute_scenario(self) -> None:
        """
        Execute the test scenario
        
        Implement test-specific logic here
        """
        pass
    
    @abstractmethod
    def validate_results(self) -> TestResult:
        """
        Validate test results
        
        Returns:
            TestResult (PASS/FAIL/ERROR)
        """
        pass
    
    def teardown(self):
        """
        Cleanup test environment
        
        Default implementation:
        - Stops measurements/platforms
        - Closes connections
        - Saves results
        """
        self.logger.info("Tearing down test environment")
        
        try:
            # Stop CANoe measurement
            if self.canoe_connection:
                self.canoe_connection.stop_measurement()
                self.conn_mgr.close_canoe_connection(f"{self.test_name}_CANoe")
            
            # Stop AutomationDesk platform
            if self.ad_connection:
                self.ad_connection.stop_platform()
                self.conn_mgr.close_automationdesk_connection(f"{self.test_name}_AD")
            
        except Exception as e:
            self.logger.error(f"Error during teardown: {str(e)}")
        
        self.logger.info("Teardown complete")
    
    def run(self) -> TestResult:
        """
        Execute complete test
        
        Returns:
            TestResult
        """
        try:
            self.logger.info(f"Starting test: {self.test_name}")
            self.start_time = time.time()
            
            # Setup
            self.logger.info("Phase 1: Setup")
            self.setup()
            
            # Execute
            self.logger.info("Phase 2: Execution")
            self.execute_scenario()
            
            # Validate
            self.logger.info("Phase 3: Validation")
            self.test_result = self.validate_results()
            
        except Exception as e:
            self.logger.error(f"Test execution error: {str(e)}", exc_info=True)
            self.test_result = TestResult.ERROR
            
        finally:
            # Teardown (always execute)
            self.logger.info("Phase 4: Teardown")
            try:
                self.teardown()
            except Exception as e:
                self.logger.error(f"Teardown error: {str(e)}")
            
            self.end_time = time.time()
            duration = self.end_time - self.start_time
            
            self.logger.info(
                f"Test completed: {self.test_name} - "
                f"Result: {self.test_result.value} - "
                f"Duration: {duration:.2f}s"
            )
        
        return self.test_result
    
    def read_ad_variable(self, variable_name: str) -> Any:
        """
        Read AutomationDesk variable
        
        Args:
            variable_name: Variable name
            
        Returns:
            Variable value
        """
        if not self.ad_connection:
            raise RuntimeError("AutomationDesk not connected")
        return self.ad_connection.read_variable(variable_name)
    
    def write_ad_variable(self, variable_name: str, value: Any):
        """
        Write AutomationDesk variable
        
        Args:
            variable_name: Variable name
            value: Value to write
        """
        if not self.ad_connection:
            raise RuntimeError("AutomationDesk not connected")
        self.ad_connection.write_variable(variable_name, value)
    
    def read_can_signal(self, message_name: str, signal_name: str) -> Any:
        """
        Read CAN signal from CANoe
        
        Args:
            message_name: CAN message name
            signal_name: Signal name
            
        Returns:
            Signal value
        """
        if not self.canoe_connection:
            raise RuntimeError("CANoe not connected")
        return self.canoe_connection.read_can_signal(message_name, signal_name)
    
    def write_can_signal(self, message_name: str, signal_name: str, value: Any):
        """
        Write CAN signal via CANoe
        
        Args:
            message_name: CAN message name
            signal_name: Signal name
            value: Value to write
        """
        if not self.canoe_connection:
            raise RuntimeError("CANoe not connected")
        self.canoe_connection.write_can_signal(message_name, signal_name, value)
