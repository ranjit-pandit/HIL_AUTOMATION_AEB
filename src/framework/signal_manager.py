"""
Signal Manager for HIL Automation
Handles signal reading, writing, and monitoring
"""

import time
import threading
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from collections import deque
import logging


@dataclass
class Signal:
    """Signal definition"""
    name: str
    path: str
    unit: str = ""
    min_value: float = None
    max_value: float = None
    initial_value: Any = 0
    current_value: Any = 0


class SignalManager:
    """
    Manages signals for HIL testing
    
    Features:
    - Signal registration and monitoring
    - Real-time signal reading/writing
    - Signal recording and buffering
    - Condition-based triggers
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize signal manager
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Signal storage
        self.signals: Dict[str, Signal] = {}
        self.signal_buffers: Dict[str, deque] = {}
        self.signal_callbacks: Dict[str, List[Callable]] = {}
        
        # Monitoring
        self.monitoring_active = False
        self.monitor_thread = None
        self.monitor_interval = 0.01  # 10ms
        
        # AutomationDesk interface (to be set externally)
        self.automation_desk_interface = None
        
    def register_signal(
        self, 
        name: str, 
        path: str, 
        unit: str = "",
        min_value: float = None,
        max_value: float = None,
        initial_value: Any = 0,
        buffer_size: int = 1000
    ):
        """
        Register a signal for monitoring
        
        Args:
            name: Signal name (short identifier)
            path: Full signal path in model
            unit: Unit of measurement
            min_value: Minimum expected value
            max_value: Maximum expected value
            initial_value: Initial value
            buffer_size: Size of signal history buffer
        """
        signal = Signal(
            name=name,
            path=path,
            unit=unit,
            min_value=min_value,
            max_value=max_value,
            initial_value=initial_value,
            current_value=initial_value
        )
        
        self.signals[name] = signal
        self.signal_buffers[name] = deque(maxlen=buffer_size)
        self.signal_callbacks[name] = []
        
        self.logger.info(f"Registered signal: {name} ({path})")
    
    def register_signals_from_config(self):
        """Register all signals from configuration"""
        signal_config = self.config.get('signals', {})
        
        # Register inputs
        for name, path in signal_config.get('inputs', {}).items():
            self.register_signal(name, path)
        
        # Register outputs
        for name, path in signal_config.get('outputs', {}).items():
            self.register_signal(name, path)
        
        self.logger.info(f"Registered {len(self.signals)} signals from config")
    
    def read_signal(self, signal_name: str) -> Any:
        """
        Read current value of a signal
        
        Args:
            signal_name: Name of signal to read
            
        Returns:
            Current signal value
        """
        if signal_name not in self.signals:
            self.logger.warning(f"Signal not registered: {signal_name}")
            return None
        
        # In real implementation, read from AutomationDesk
        # For now, return cached value
        return self.signals[signal_name].current_value
    
    def write_signal(self, signal_name: str, value: Any):
        """
        Write value to a signal
        
        Args:
            signal_name: Name of signal to write
            value: Value to write
        """
        if signal_name not in self.signals:
            self.logger.warning(f"Signal not registered: {signal_name}")
            return
        
        signal = self.signals[signal_name]
        
        # Validate range
        if signal.min_value is not None and value < signal.min_value:
            self.logger.warning(
                f"Value {value} below min {signal.min_value} for {signal_name}"
            )
        if signal.max_value is not None and value > signal.max_value:
            self.logger.warning(
                f"Value {value} above max {signal.max_value} for {signal_name}"
            )
        
        # In real implementation, write to AutomationDesk
        signal.current_value = value
        self._add_to_buffer(signal_name, value)
        self._trigger_callbacks(signal_name, value)
        
        self.logger.debug(f"Signal written: {signal_name} = {value}")
    
    def read_multiple_signals(self, signal_names: List[str]) -> Dict[str, Any]:
        """
        Read multiple signals at once
        
        Args:
            signal_names: List of signal names
            
        Returns:
            Dictionary of signal_name: value
        """
        return {name: self.read_signal(name) for name in signal_names}
    
    def write_multiple_signals(self, signal_values: Dict[str, Any]):
        """
        Write multiple signals at once
        
        Args:
            signal_values: Dictionary of signal_name: value
        """
        for name, value in signal_values.items():
            self.write_signal(name, value)
    
    def get_signal_history(self, signal_name: str, count: int = None) -> List[Any]:
        """
        Get signal history from buffer
        
        Args:
            signal_name: Name of signal
            count: Number of values to return (None = all)
            
        Returns:
            List of historical values
        """
        if signal_name not in self.signal_buffers:
            return []
        
        buffer = self.signal_buffers[signal_name]
        if count is None:
            return list(buffer)
        return list(buffer)[-count:]
    
    def register_callback(
        self, 
        signal_name: str, 
        callback: Callable[[str, Any], None]
    ):
        """
        Register callback for signal value changes
        
        Args:
            signal_name: Signal to monitor
            callback: Function to call when signal changes
        """
        if signal_name not in self.signal_callbacks:
            self.signal_callbacks[signal_name] = []
        
        self.signal_callbacks[signal_name].append(callback)
        self.logger.debug(f"Registered callback for {signal_name}")
    
    def start_monitoring(self, interval: float = 0.01):
        """
        Start continuous signal monitoring
        
        Args:
            interval: Monitoring interval in seconds
        """
        if self.monitoring_active:
            self.logger.warning("Monitoring already active")
            return
        
        self.monitor_interval = interval
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        self.logger.info(f"Started signal monitoring (interval: {interval}s)")
    
    def stop_monitoring(self):
        """Stop signal monitoring"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        
        self.logger.info("Stopped signal monitoring")
    
    def _monitor_loop(self):
        """Internal monitoring loop"""
        while self.monitoring_active:
            for signal_name in self.signals.keys():
                value = self.read_signal(signal_name)
                self._add_to_buffer(signal_name, value)
            
            time.sleep(self.monitor_interval)
    
    def _add_to_buffer(self, signal_name: str, value: Any):
        """Add value to signal buffer"""
        if signal_name in self.signal_buffers:
            timestamp = time.time()
            self.signal_buffers[signal_name].append((timestamp, value))
    
    def _trigger_callbacks(self, signal_name: str, value: Any):
        """Trigger callbacks for signal"""
        if signal_name in self.signal_callbacks:
            for callback in self.signal_callbacks[signal_name]:
                try:
                    callback(signal_name, value)
                except Exception as e:
                    self.logger.error(
                        f"Callback error for {signal_name}: {str(e)}"
                    )
    
    def wait_for_signal_condition(
        self,
        signal_name: str,
        condition: Callable[[Any], bool],
        timeout: float = 5.0,
        poll_interval: float = 0.01
    ) -> bool:
        """
        Wait for signal to meet a condition
        
        Args:
            signal_name: Signal to monitor
            condition: Function that returns True when condition met
            timeout: Maximum wait time
            poll_interval: Polling interval
            
        Returns:
            True if condition met, False if timeout
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            value = self.read_signal(signal_name)
            if condition(value):
                return True
            time.sleep(poll_interval)
        
        self.logger.warning(
            f"Timeout waiting for condition on {signal_name}"
        )
        return False
    
    def create_signal_profile(
        self,
        signal_name: str,
        timestamps: List[float],
        values: List[Any]
    ) -> List[tuple]:
        """
        Create a signal profile for open loop testing
        
        Args:
            signal_name: Signal name
            timestamps: List of timestamps
            values: List of values
            
        Returns:
            List of (timestamp, value) tuples
        """
        if len(timestamps) != len(values):
            raise ValueError("Timestamps and values must have same length")
        
        return list(zip(timestamps, values))
    
    def apply_signal_profile(
        self,
        signal_name: str,
        profile: List[tuple],
        blocking: bool = True
    ):
        """
        Apply a signal profile
        
        Args:
            signal_name: Signal to apply profile to
            profile: List of (timestamp, value) tuples
            blocking: Wait for profile completion if True
        """
        def apply():
            start_time = time.time()
            for timestamp, value in profile:
                elapsed = time.time() - start_time
                wait_time = timestamp - elapsed
                if wait_time > 0:
                    time.sleep(wait_time)
                self.write_signal(signal_name, value)
        
        if blocking:
            apply()
        else:
            thread = threading.Thread(target=apply)
            thread.daemon = True
            thread.start()
    
    def get_signal_statistics(
        self,
        signal_name: str
    ) -> Dict[str, float]:
        """
        Calculate statistics for a signal's history
        
        Args:
            signal_name: Signal name
            
        Returns:
            Dictionary with min, max, mean, std
        """
        import numpy as np
        
        history = self.get_signal_history(signal_name)
        if not history:
            return {}
        
        # Extract values (timestamps are included in buffer)
        values = [v[1] if isinstance(v, tuple) else v for v in history]
        
        try:
            return {
                'min': float(np.min(values)),
                'max': float(np.max(values)),
                'mean': float(np.mean(values)),
                'std': float(np.std(values)),
                'count': len(values)
            }
        except Exception as e:
            self.logger.error(f"Error calculating statistics: {str(e)}")
            return {}
