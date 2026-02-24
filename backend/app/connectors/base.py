"""
Base Connector - Abstract base class for all connectors
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime


class BaseConnector(ABC):
    """Abstract base class for external system connectors"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.connected = False
        self.last_connection_time: Optional[datetime] = None
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to the external system"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        """Close connection to the external system"""
        pass
    
    @abstractmethod
    async def test_connection(self) -> bool:
        """Test if connection is alive"""
        pass
    
    @abstractmethod
    async def get_invoices(self, **filters) -> List[Dict[str, Any]]:
        """Fetch invoices from the external system"""
        pass
    
    @abstractmethod
    async def get_invoice_detail(self, invoice_id: str) -> Dict[str, Any]:
        """Fetch single invoice details"""
        pass
    
    async def health_check(self) -> Dict[str, Any]:
        """Check connector health"""
        is_connected = await self.test_connection()
        return {
            "connected": is_connected,
            "last_connection": self.last_connection_time.isoformat() if self.last_connection_time else None,
            "config_valid": self._validate_config()
        }
    
    def _validate_config(self) -> bool:
        """Validate connector configuration"""
        return True
    
    def _transform_response(self, data: Any) -> Dict[str, Any]:
        """Transform external system response to standard format"""
        return data
