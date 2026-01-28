"""
dSPACE AutomationDesk Connection Module

Provides modular, reusable connection class for dSPACE AutomationDesk.
Supports multiple independent instances for parallel test execution.
"""

import logging
import time
from typing import Dict, Any, Optional, List
from pathlib import Path
import threading


class AutomationDeskConnection:
    """
    Connection handler for dSPACE AutomationDesk
    
    Features:
    - Independent connection instances
    - Platform lifecycle management
    - Variable read/write operations
    - Capture control
    - Thread-safe operations
    """
    
    def __init__(
        self, 
        instance_name: str,
        workspace_path: str,
        auto_connect: bool = False
    ):
        """
        Initialize AutomationDesk connection
        
        Args:
            instance_name: Unique identifier for this connection instance
            workspace_path: Path to AutomationDesk workspace
            auto_connect: Automatically connect on initialization
        """
        self.instance_name = instance_name
        self.workspace_path = workspace_path
        self.logger = logging.getLogger(f"{__name__}.{instance_name}")
        
        # Connection state
        self.connected = False
        self.platform_running = False
        
        # AutomationDesk objects (set when connected)
        self.application = None
        self.experiment = None
        self.platform = None
        self.variables = {}
        
        # Thread lock for thread-safe operations
        self._lock = threading.Lock()
        
        if auto_connect:
            self.connect()
    
    def connect(self) -> bool:
        """
        Establish connection to AutomationDesk
        
        Returns:
            True if connection successful
        """
        with self._lock:
            if self.connected:
                self.logger.warning("Already connected")
                return True
            
            try:
                self.logger.info(f"Connecting to AutomationDesk: {self.instance_name}")
                
                # Import AutomationDesk API
                # In production: import dspace.automationdesk as ad
                # For demo: simulated connection
                
                # self.application = ad.Application()
                # self.application.Show()
                
                # Simulated connection for demo
                self.application = f"AD_Application_{self.instance_name}"
                
                self.connected = True
                self.logger.info("Connection established successfully")
                return True
                
            except Exception as e:
                self.logger.error(f"Connection failed: {str(e)}")
                return False
    
    def disconnect(self):
        """Disconnect from AutomationDesk"""
        with self._lock:
            if not self.connected:
                return
            
            try:
                # Stop platform if running
                if self.platform_running:
                    self.stop_platform()
                
                # Close application
                # In production: self.application.Close()
                
                self.application = None
                self.experiment = None
                self.platform = None
                self.variables.clear()
                self.connected = False
                
                self.logger.info("Disconnected successfully")
                
            except Exception as e:
                self.logger.error(f"Disconnect error: {str(e)}")
    
    def load_experiment(self, experiment_name: str) -> bool:
        """
        Load an AutomationDesk experiment
        
        Args:
            experiment_name: Name of experiment (without .adexp extension)
            
        Returns:
            True if experiment loaded successfully
        """
        with self._lock:
            if not self.connected:
                self.logger.error("Not connected to AutomationDesk")
                return False
            
            try:
                exp_path = Path(self.workspace_path) / f"{experiment_name}.adexp"
                self.logger.info(f"Loading experiment: {exp_path}")
                
                # In production:
                # self.experiment = self.application.OpenExperiment(str(exp_path))
                
                # Simulated for demo
                self.experiment = {
                    'name': experiment_name,
                    'path': str(exp_path),
                    'variables': {},
                    'capture': None
                }
                
                # Cache variable references
                self._cache_variables()
                
                self.logger.info(f"Experiment loaded: {experiment_name}")
                return True
                
            except Exception as e:
                self.logger.error(f"Failed to load experiment: {str(e)}")
                return False
    
    def start_platform(self, timeout: float = 30.0) -> bool:
        """
        Start HIL platform
        
        Args:
            timeout: Maximum wait time for platform start
            
        Returns:
            True if platform started successfully
        """
        with self._lock:
            if not self.experiment:
                self.logger.error("No experiment loaded")
                return False
            
            if self.platform_running:
                self.logger.warning("Platform already running")
                return True
            
            try:
                self.logger.info("Starting HIL platform...")
                
                # In production:
                # self.platform = self.experiment.Platform
                # self.platform.Start()
                # Wait for platform ready state
                
                # Simulated for demo
                self.platform = f"Platform_{self.instance_name}"
                time.sleep(1.0)  # Simulate startup time
                
                self.platform_running = True
                self.logger.info("Platform started successfully")
                return True
                
            except Exception as e:
                self.logger.error(f"Failed to start platform: {str(e)}")
                return False
    
    def stop_platform(self) -> bool:
        """
        Stop HIL platform
        
        Returns:
            True if platform stopped successfully
        """
        with self._lock:
            if not self.platform_running:
                return True
            
            try:
                self.logger.info("Stopping HIL platform...")
                
                # In production:
                # self.platform.Stop()
                
                self.platform_running = False
                self.logger.info("Platform stopped successfully")
                return True
                
            except Exception as e:
                self.logger.error(f"Failed to stop platform: {str(e)}")
                return False
    
    def _cache_variables(self):
        """Cache variable references for faster access"""
        # In production, enumerate and cache all variables
        # self.variables = {var.Name: var for var in self.experiment.Variables}
        pass
    
    def read_variable(self, variable_name: str) -> Any:
        """
        Read variable value
        
        Args:
            variable_name: Name of variable
            
        Returns:
            Variable value or None if error
        """
        if not self.experiment:
            self.logger.error("No experiment loaded")
            return None
        
        try:
            # In production:
            # return self.experiment.Variables[variable_name].Value
            
            # Simulated for demo
            return self.experiment['variables'].get(variable_name, 0)
            
        except Exception as e:
            self.logger.error(f"Failed to read variable {variable_name}: {str(e)}")
            return None
    
    def write_variable(self, variable_name: str, value: Any) -> bool:
        """
        Write variable value
        
        Args:
            variable_name: Name of variable
            value: Value to write
            
        Returns:
            True if write successful
        """
        if not self.experiment:
            self.logger.error("No experiment loaded")
            return False
        
        try:
            # In production:
            # self.experiment.Variables[variable_name].Value = value
            
            # Simulated for demo
            self.experiment['variables'][variable_name] = value
            
            self.logger.debug(f"Variable written: {variable_name} = {value}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to write variable {variable_name}: {str(e)}")
            return False
    
    def read_multiple_variables(self, variable_names: List[str]) -> Dict[str, Any]:
        """
        Read multiple variables at once
        
        Args:
            variable_names: List of variable names
            
        Returns:
            Dictionary of variable_name: value
        """
        return {name: self.read_variable(name) for name in variable_names}
    
    def write_multiple_variables(self, variables: Dict[str, Any]) -> bool:
        """
        Write multiple variables at once
        
        Args:
            variables: Dictionary of variable_name: value
            
        Returns:
            True if all writes successful
        """
        success = True
        for name, value in variables.items():
            if not self.write_variable(name, value):
                success = False
        return success
    
    def start_capture(self) -> bool:
        """
        Start data capture
        
        Returns:
            True if capture started
        """
        if not self.experiment:
            self.logger.error("No experiment loaded")
            return False
        
        try:
            self.logger.info("Starting data capture...")
            
            # In production:
            # self.experiment.Capture.Start()
            
            self.logger.info("Capture started")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start capture: {str(e)}")
            return False
    
    def stop_capture(self) -> bool:
        """
        Stop data capture
        
        Returns:
            True if capture stopped
        """
        if not self.experiment:
            return True
        
        try:
            self.logger.info("Stopping data capture...")
            
            # In production:
            # self.experiment.Capture.Stop()
            
            self.logger.info("Capture stopped")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to stop capture: {str(e)}")
            return False
    
    def is_connected(self) -> bool:
        """Check if connected"""
        return self.connected
    
    def is_platform_running(self) -> bool:
        """Check if platform is running"""
        return self.platform_running
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get connection status
        
        Returns:
            Dictionary with status information
        """
        return {
            'instance_name': self.instance_name,
            'connected': self.connected,
            'platform_running': self.platform_running,
            'experiment_loaded': self.experiment is not None,
            'experiment_name': self.experiment.get('name') if self.experiment else None
        }
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
    
    def __repr__(self):
        return f"AutomationDeskConnection(instance='{self.instance_name}', connected={self.connected})"
