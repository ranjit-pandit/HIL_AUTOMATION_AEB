"""Connections package initialization"""

from .automationdesk_connection import AutomationDeskConnection
from .canoe_connection import CANoeConnection
from .connection_manager import ConnectionManager, ConnectionType, get_connection_manager

__all__ = [
    'AutomationDeskConnection',
    'CANoeConnection',
    'ConnectionManager',
    'ConnectionType',
    'get_connection_manager'
]
