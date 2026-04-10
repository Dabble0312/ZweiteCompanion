# Brain System - Plugin Development Guide

This guide explains how to create custom plugins for the Brain System to connect your favorite note-taking apps.

## Plugin Architecture

All plugins inherit from the `BasePlugin` abstract class which defines the following interface:

### Required Methods

1. **`connect()`** - Establish connection to the note-taking service
2. **`disconnect()`** - Clean up and disconnect
3. **`fetch_notes()`** - Retrieve notes from the source
4. **`test_connection()`** - Verify the connection is working

### Optional Methods

- **`get_config_schema()`** - Define configuration requirements
- **`validate_config()`** - Validate plugin configuration

## Creating a New Plugin

### Step 1: Create the Plugin File

Create a new file in `brain_system/plugins/` directory:

```python
"""
MyApp Plugin for Brain System
"""

from typing import List, Dict, Any, Optional
from brain_system.plugins import BasePlugin


class MyAppPlugin(BasePlugin):
    name = "MyApp Plugin"
    description = "Sync notes from MyApp"
    version = "1.0.0"
    source_type = "myapp"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        # Initialize your client here
    
    def get_config_schema(self) -> Dict[str, Any]:
        return {
            'required': ['api_key'],
            'optional': ['workspace_id', 'region']
        }
    
    def connect(self) -> bool:
        """Connect to MyApp API"""
        try:
            api_key = self.config.get('api_key')
            # Initialize your client with the API key
            # self.client = MyAppClient(api_key)
            self.is_connected = True
            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Disconnect from MyApp"""
        # Clean up resources
        self.is_connected = False
    
    def test_connection(self) -> bool:
        """Test if connection is working"""
        if not self.is_connected:
            return False
        # Make a simple API call to verify
        # return self.client.ping()
        return True
    
    def fetch_notes(self) -> List[Dict[str, Any]]:
        """Fetch notes from MyApp"""
        if not self.is_connected:
            raise RuntimeError("Not connected")
        
        notes = []
        # Fetch notes from your service
        # for item in self.client.get_notes():
        #     note = self._convert_to_standard_format(item)
        #     notes.append(note)
        
        return notes
    
    def _convert_to_standard_format(self, item: Any) -> Dict[str, Any]:
        """Convert native format to Brain System standard format"""
        return {
            'id': f"myapp_{item.id}",
            'source': 'myapp',
            'source_id': str(item.id),
            'title': item.title or 'Untitled',
            'content': item.content,
            'tags': item.tags or [],
            'metadata': {
                'url': item.url,
                'created_time': item.created_at.isoformat(),
                'updated_time': item.updated_at.isoformat()
            },
            'created_at': item.created_at.isoformat(),
            'updated_at': item.updated_at.isoformat()
        }
```

### Step 2: Register Your Plugin

In `brain_system/api/main.py`, add your plugin:

```python
from brain_system.plugins.myapp_plugin import MyAppPlugin

# Register the plugin
plugin_manager.register_plugin(MyAppPlugin)
```

### Step 3: Update Requirements

If your plugin needs additional dependencies, add them to `requirements.txt`.

## Standard Note Format

All plugins must convert notes to this standard format:

```python
{
    'id': str,              # Unique ID (prefix with source name)
    'source': str,          # Source identifier (e.g., 'notion', 'myapp')
    'source_id': str,       # Original ID in the source system
    'title': str,           # Note title
    'content': str,         # Note content
    'tags': List[str],      # List of tag names
    'metadata': Dict,       # Additional metadata
    'created_at': str,      # ISO format datetime
    'updated_at': str       # ISO format datetime
}
```

## Configuration Management

Plugins can define their configuration schema:

```python
def get_config_schema(self) -> Dict[str, Any]:
    return {
        'required': ['api_key', 'workspace_id'],
        'optional': [
            {'name': 'region', 'default': 'us-east-1'},
            {'name': 'sync_interval', 'default': 300}
        ]
    }
```

Users can provide configuration via:
1. API request when connecting the plugin
2. Environment variables
3. Configuration file

## Best Practices

1. **Error Handling**: Always handle exceptions gracefully
2. **Rate Limiting**: Respect API rate limits
3. **Authentication**: Never store credentials in code
4. **Logging**: Add logging for debugging
5. **Testing**: Write tests for your plugin
6. **Documentation**: Document configuration options

## Testing Your Plugin

Create a test script:

```python
from brain_system.plugins.myapp_plugin import MyAppPlugin

plugin = MyAppPlugin({
    'api_key': 'your-test-key'
})

if plugin.connect():
    print("Connected!")
    notes = plugin.fetch_notes()
    print(f"Fetched {len(notes)} notes")
    plugin.disconnect()
else:
    print("Connection failed")
```

## Example Plugins

See existing plugins for reference:
- `notion_plugin.py` - Notion integration
- `filesystem_plugin.py` - Local file system monitoring

## Need Help?

Check the README.md for general documentation or open an issue for support.
