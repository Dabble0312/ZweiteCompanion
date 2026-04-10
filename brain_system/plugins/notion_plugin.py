"""
Notion Plugin for Brain System

Connects to Notion API to fetch notes and pages.
"""

import os
from datetime import datetime
from typing import List, Dict, Any, Optional

from . import BasePlugin


class NotionPlugin(BasePlugin):
    """
    Plugin for connecting to Notion and fetching notes.
    
    Configuration:
        - api_key: Notion integration API key
        - database_id: ID of the database to sync (optional)
    """
    
    name = "Notion Plugin"
    description = "Sync notes from Notion workspaces"
    version = "1.0.0"
    source_type = "notion"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.client = None
    
    def get_config_schema(self) -> Dict[str, Any]:
        return {
            'required': ['api_key'],
            'optional': ['database_id']
        }
    
    def connect(self) -> bool:
        """Connect to Notion API"""
        try:
            from notion_client import Client
            
            api_key = self.config.get('api_key') or os.getenv('NOTION_API_KEY')
            if not api_key:
                raise ValueError("Notion API key not provided")
            
            self.client = Client(auth=api_key)
            
            # Test connection
            self.client.users.me()
            self.is_connected = True
            return True
            
        except Exception as e:
            print(f"Failed to connect to Notion: {e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Disconnect from Notion"""
        self.client = None
        self.is_connected = False
    
    def test_connection(self) -> bool:
        """Test Notion connection"""
        if not self.client:
            return False
        
        try:
            self.client.users.me()
            return True
        except Exception:
            return False
    
    def fetch_notes(self) -> List[Dict[str, Any]]:
        """Fetch notes from Notion"""
        if not self.is_connected:
            raise RuntimeError("Not connected to Notion")
        
        notes = []
        database_id = self.config.get('database_id')
        
        if database_id:
            # Fetch from specific database
            response = self.client.databases.query(database_id=database_id)
            for page in response.get('results', []):
                note = self._convert_page_to_note(page)
                if note:
                    notes.append(note)
        else:
            # Search all pages
            response = self.client.search(filter={'value': 'page'})
            for page in response.get('results', []):
                note = self._convert_page_to_note(page)
                if note:
                    notes.append(note)
        
        return notes
    
    def _convert_page_to_note(self, page: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Convert a Notion page to our standard note format"""
        try:
            # Extract title
            title = ""
            if 'properties' in page and 'title' in page['properties']:
                title_property = page['properties']['title']
                if 'title' in title_property and len(title_property['title']) > 0:
                    title = title_property['title'][0].get('plain_text', '')
            
            # Extract content (blocks)
            content = self._extract_page_content(page['id'])
            
            # Extract tags/labels if available
            tags = []
            if 'properties' in page:
                for prop_name, prop_value in page['properties'].items():
                    if prop_value.get('type') == 'multi_select':
                        for select in prop_value.get('multi_select', []):
                            tags.append(select.get('name', ''))
                    elif prop_value.get('type') == 'select':
                        select = prop_value.get('select')
                        if select:
                            tags.append(select.get('name', ''))
            
            # Get dates
            created_at = page.get('created_time', datetime.utcnow().isoformat())
            updated_at = page.get('last_edited_time', datetime.utcnow().isoformat())
            
            return {
                'id': f"notion_{page['id']}",
                'source': 'notion',
                'source_id': page['id'],
                'title': title or 'Untitled',
                'content': content,
                'tags': tags,
                'metadata': {
                    'url': page.get('url', ''),
                    'created_time': created_at,
                    'updated_time': updated_at
                },
                'created_at': created_at,
                'updated_at': updated_at
            }
            
        except Exception as e:
            print(f"Error converting Notion page: {e}")
            return None
    
    def _extract_page_content(self, page_id: str) -> str:
        """Extract text content from page blocks"""
        try:
            blocks = self.client.blocks.children.list(block_id=page_id)
            content_parts = []
            
            for block in blocks.get('results', []):
                block_type = block.get('type')
                if block_type in ['paragraph', 'heading_1', 'heading_2', 'heading_3', 
                                  'bulleted_list_item', 'numbered_list_item', 'quote']:
                    if 'rich_text' in block[block_type]:
                        text = ''.join(
                            rt.get('plain_text', '') 
                            for rt in block[block_type]['rich_text']
                        )
                        content_parts.append(text)
            
            return '\n\n'.join(content_parts)
            
        except Exception as e:
            print(f"Error extracting page content: {e}")
            return ""
