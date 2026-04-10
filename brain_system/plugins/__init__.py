"""
Plugin System for Brain System

This module provides the base plugin interface and plugin manager.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class BasePlugin(ABC):
    """
    Abstract base class for all note-taking app plugins.
    
    To create a new plugin, inherit from this class and implement
    the required methods.
    """
    
    # Plugin metadata
    name: str = "Base Plugin"
    description: str = "Base plugin for note-taking apps"
    version: str = "1.0.0"
    source_type: str = "generic"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the plugin.
        
        Args:
            config: Configuration dictionary with API keys, endpoints, etc.
        """
        self.config = config or {}
        self.is_connected = False
    
    @abstractmethod
    def connect(self) -> bool:
        """
        Establish connection to the note-taking service.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        pass
    
    @abstractmethod
    def disconnect(self):
        """Disconnect from the note-taking service"""
        pass
    
    @abstractmethod
    def fetch_notes(self) -> List[Dict[str, Any]]:
        """
        Fetch notes from the source.
        
        Returns:
            List of note dictionaries with standard format
        """
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """
        Test if the connection is working.
        
        Returns:
            bool: True if connection is working, False otherwise
        """
        pass
    
    def get_config_schema(self) -> Dict[str, Any]:
        """
        Return the configuration schema for this plugin.
        
        Returns:
            Dict describing required and optional config fields
        """
        return {
            'required': [],
            'optional': []
        }
    
    def validate_config(self) -> bool:
        """
        Validate the current configuration.
        
        Returns:
            bool: True if configuration is valid, False otherwise
        """
        schema = self.get_config_schema()
        for field in schema.get('required', []):
            if field not in self.config:
                return False
        return True


class PluginManager:
    """
    Manages plugin registration, loading, and lifecycle.
    """
    
    def __init__(self):
        self.plugins: Dict[str, BasePlugin] = {}
        self.available_plugins: Dict[str, type] = {}
    
    def register_plugin(self, plugin_class: type):
        """
        Register a plugin class for later instantiation.
        
        Args:
            plugin_class: Plugin class (subclass of BasePlugin)
        """
        if not issubclass(plugin_class, BasePlugin):
            raise ValueError("Plugin must inherit from BasePlugin")
        
        source_type = plugin_class.source_type
        self.available_plugins[source_type] = plugin_class
    
    def load_plugin(self, source_type: str, config: Dict[str, Any] = None) -> BasePlugin:
        """
        Load and instantiate a plugin.
        
        Args:
            source_type: Type identifier of the plugin
            config: Configuration for the plugin
            
        Returns:
            Instantiated plugin object
        """
        if source_type not in self.available_plugins:
            raise ValueError(f"Plugin '{source_type}' not found")
        
        plugin_class = self.available_plugins[source_type]
        plugin = plugin_class(config)
        self.plugins[source_type] = plugin
        
        return plugin
    
    def get_plugin(self, source_type: str) -> Optional[BasePlugin]:
        """Get an instantiated plugin by source type"""
        return self.plugins.get(source_type)
    
    def unload_plugin(self, source_type: str):
        """Unload a plugin"""
        if source_type in self.plugins:
            plugin = self.plugins[source_type]
            plugin.disconnect()
            del self.plugins[source_type]
    
    def list_available_plugins(self) -> List[Dict[str, str]]:
        """List all available plugin types"""
        return [
            {
                'name': plugin.name,
                'source_type': source_type,
                'description': plugin.description,
                'version': plugin.version
            }
            for source_type, plugin in self.available_plugins.items()
        ]
    
    def list_loaded_plugins(self) -> List[str]:
        """List all currently loaded plugins"""
        return list(self.plugins.keys())
