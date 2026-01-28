"""
Connection Manager

Manages multiple connection instances for parallel test execution.
Provides connection pooling and lifecycle management.
"""

import logging
from typing import Dict, Optional, Type, Any
from enum import Enum
import threading

from connections.automationdesk_connection import AutomationDeskConnection
from connections.canoe_connection import CANoeConnection


class ConnectionType(Enum):
    """Types of connections"""
    AUTOMATION_DESK = "automationdesk"
    CANOE = "canoe"


class ConnectionManager:
    """
    Centralized connection management for HIL tools
    
    Features:
    - Multiple independent connections
    - Connection pooling
    - Thread-safe operations
    - Automatic cleanup
    """
    
    # Singleton instance
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """Singleton pattern"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize connection manager"""
        if hasattr(self, '_initialized'):
            return
        
        self.logger = logging.getLogger(__name__)
        
        # Connection registries
        self.automationdesk_connections: Dict[str, AutomationDeskConnection] = {}
        self.canoe_connections: Dict[str, CANoeConnection] = {}
        
        # Thread lock
        self._registry_lock = threading.Lock()
        
        self._initialized = True
        self.logger.info("Connection Manager initialized")
    
    def create_automationdesk_connection(
        self,
        instance_name: str,
        workspace_path: str,
        auto_connect: bool = True
    ) -> AutomationDeskConnection:
        """
        Create new AutomationDesk connection instance
        
        Args:
            instance_name: Unique identifier for this connection
            workspace_path: Path to AutomationDesk workspace
            auto_connect: Automatically connect on creation
            
        Returns:
            AutomationDeskConnection instance
        """
        with self._registry_lock:
            if instance_name in self.automationdesk_connections:
                self.logger.warning(f"Connection '{instance_name}' already exists, returning existing")
                return self.automationdesk_connections[instance_name]
            
            connection = AutomationDeskConnection(
                instance_name=instance_name,
                workspace_path=workspace_path,
                auto_connect=auto_connect
            )
            
            self.automationdesk_connections[instance_name] = connection
            self.logger.info(f"Created AutomationDesk connection: {instance_name}")
            
            return connection
    
    def create_canoe_connection(
        self,
        instance_name: str,
        configuration_path: str,
        auto_connect: bool = True
    ) -> CANoeConnection:
        """
        Create new CANoe connection instance
        
        Args:
            instance_name: Unique identifier for this connection
            configuration_path: Path to CANoe configuration
            auto_connect: Automatically connect on creation
            
        Returns:
            CANoeConnection instance
        """
        with self._registry_lock:
            if instance_name in self.canoe_connections:
                self.logger.warning(f"Connection '{instance_name}' already exists, returning existing")
                return self.canoe_connections[instance_name]
            
            connection = CANoeConnection(
                instance_name=instance_name,
                configuration_path=configuration_path,
                auto_connect=auto_connect
            )
            
            self.canoe_connections[instance_name] = connection
            self.logger.info(f"Created CANoe connection: {instance_name}")
            
            return connection
    
    def get_automationdesk_connection(self, instance_name: str) -> Optional[AutomationDeskConnection]:
        """
        Get existing AutomationDesk connection
        
        Args:
            instance_name: Connection instance name
            
        Returns:
            Connection instance or None if not found
        """
        return self.automationdesk_connections.get(instance_name)
    
    def get_canoe_connection(self, instance_name: str) -> Optional[CANoeConnection]:
        """
        Get existing CANoe connection
        
        Args:
            instance_name: Connection instance name
            
        Returns:
            Connection instance or None if not found
        """
        return self.canoe_connections.get(instance_name)
    
    def close_automationdesk_connection(self, instance_name: str):
        """
        Close and remove AutomationDesk connection
        
        Args:
            instance_name: Connection instance name
        """
        with self._registry_lock:
            if instance_name in self.automationdesk_connections:
                connection = self.automationdesk_connections[instance_name]
                connection.disconnect()
                del self.automationdesk_connections[instance_name]
                self.logger.info(f"Closed AutomationDesk connection: {instance_name}")
    
    def close_canoe_connection(self, instance_name: str):
        """
        Close and remove CANoe connection
        
        Args:
            instance_name: Connection instance name
        """
        with self._registry_lock:
            if instance_name in self.canoe_connections:
                connection = self.canoe_connections[instance_name]
                connection.disconnect()
                del self.canoe_connections[instance_name]
                self.logger.info(f"Closed CANoe connection: {instance_name}")
    
    def close_all_connections(self):
        """Close all active connections"""
        with self._registry_lock:
            # Close all AutomationDesk connections
            for instance_name in list(self.automationdesk_connections.keys()):
                self.close_automationdesk_connection(instance_name)
            
            # Close all CANoe connections
            for instance_name in list(self.canoe_connections.keys()):
                self.close_canoe_connection(instance_name)
            
            self.logger.info("All connections closed")
    
    def get_all_statuses(self) -> Dict[str, Any]:
        """
        Get status of all connections
        
        Returns:
            Dictionary with status of all connections
        """
        return {
            'automationdesk': {
                name: conn.get_status()
                for name, conn in self.automationdesk_connections.items()
            },
            'canoe': {
                name: conn.get_status()
                for name, conn in self.canoe_connections.items()
            }
        }
    
    def __repr__(self):
        ad_count = len(self.automationdesk_connections)
        canoe_count = len(self.canoe_connections)
        return f"ConnectionManager(AutomationDesk={ad_count}, CANoe={canoe_count})"


# Convenience function to get singleton instance
def get_connection_manager() -> ConnectionManager:
    """Get singleton connection manager instance"""
    return ConnectionManager()
