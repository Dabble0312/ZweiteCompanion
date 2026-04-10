"""
File System Plugin for Brain System

Monitors local directories for markdown and text files.
"""

import os
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from . import BasePlugin


class FileSystemPlugin(BasePlugin):
    """
    Plugin for monitoring local file system directories.
    
    Configuration:
        - directory: Path to directory to monitor
        - extensions: List of file extensions to include (default: ['.md', '.txt'])
        - recursive: Whether to search subdirectories (default: True)
    """
    
    name = "File System Plugin"
    description = "Sync notes from local markdown and text files"
    version = "1.0.0"
    source_type = "filesystem"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.directory = config.get('directory', '.') if config else '.'
        self.extensions = config.get('extensions', ['.md', '.txt']) if config else ['.md', '.txt']
        self.recursive = config.get('recursive', True) if config else True
        self.file_hashes: Dict[str, str] = {}  # Track file changes
    
    def get_config_schema(self) -> Dict[str, Any]:
        return {
            'required': ['directory'],
            'optional': ['extensions', 'recursive']
        }
    
    def connect(self) -> bool:
        """Verify the directory exists"""
        try:
            path = Path(self.directory)
            if not path.exists():
                raise ValueError(f"Directory does not exist: {self.directory}")
            if not path.is_dir():
                raise ValueError(f"Path is not a directory: {self.directory}")
            
            self.is_connected = True
            return True
            
        except Exception as e:
            print(f"Failed to connect to file system: {e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Disconnect from file system"""
        self.is_connected = False
        self.file_hashes = {}
    
    def test_connection(self) -> bool:
        """Test if directory is accessible"""
        try:
            path = Path(self.directory)
            return path.exists() and path.is_dir()
        except Exception:
            return False
    
    def fetch_notes(self) -> List[Dict[str, Any]]:
        """Fetch notes from the file system"""
        if not self.is_connected:
            raise RuntimeError("Not connected to file system")
        
        notes = []
        path = Path(self.directory)
        
        # Get all matching files
        if self.recursive:
            files = list(path.rglob('*'))
        else:
            files = list(path.glob('*'))
        
        for file_path in files:
            # Check if it's a file with matching extension
            if not file_path.is_file():
                continue
            
            if file_path.suffix.lower() not in self.extensions:
                continue
            
            # Skip hidden files
            if file_path.name.startswith('.'):
                continue
            
            note = self._convert_file_to_note(file_path)
            if note:
                notes.append(note)
        
        return notes
    
    def _convert_file_to_note(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Convert a file to our standard note format"""
        try:
            # Read file content
            content = file_path.read_text(encoding='utf-8')
            
            # Generate unique ID based on file path
            file_id = hashlib.md5(str(file_path.absolute()).encode()).hexdigest()
            note_id = f"fs_{file_id}"
            
            # Extract title from first line or filename
            title = self._extract_title(content, file_path.name)
            
            # Extract tags from frontmatter or hashtags
            tags = self._extract_tags(content)
            
            # Get file stats
            stat = file_path.stat()
            created_at = datetime.fromtimestamp(stat.st_ctime).isoformat()
            updated_at = datetime.fromtimestamp(stat.st_mtime).isoformat()
            
            # Calculate hash to detect changes
            current_hash = hashlib.md5(content.encode()).hexdigest()
            self.file_hashes[str(file_path)] = current_hash
            
            return {
                'id': note_id,
                'source': 'filesystem',
                'source_id': str(file_path.absolute()),
                'title': title,
                'content': content,
                'tags': tags,
                'metadata': {
                    'file_path': str(file_path),
                    'file_size': stat.st_size,
                    'extension': file_path.suffix
                },
                'created_at': created_at,
                'updated_at': updated_at
            }
            
        except Exception as e:
            print(f"Error converting file {file_path}: {e}")
            return None
    
    def _extract_title(self, content: str, filename: str) -> str:
        """Extract title from content or use filename"""
        lines = content.split('\n')
        
        # Check for markdown heading
        for line in lines[:5]:  # Check first 5 lines
            if line.startswith('# '):
                return line[2:].strip()
        
        # Check for YAML frontmatter title
        if content.startswith('---'):
            lines = content.split('\n')
            in_frontmatter = False
            for line in lines:
                if line == '---':
                    in_frontmatter = not in_frontmatter
                    continue
                if in_frontmatter and line.startswith('title:'):
                    return line[6:].strip().strip('"\'')
        
        # Use filename without extension
        return Path(filename).stem
    
    def _extract_tags(self, content: str) -> List[str]:
        """Extract tags from content"""
        import re
        tags = []
        
        # Check for YAML frontmatter tags
        if content.startswith('---'):
            lines = content.split('\n')
            in_frontmatter = False
            tag_line = ""
            for line in lines:
                if line == '---':
                    in_frontmatter = not in_frontmatter
                    continue
                if in_frontmatter and line.startswith('tags:'):
                    tag_line = line[5:].strip()
                    break
            
            if tag_line:
                # Parse YAML-style tags
                if tag_line.startswith('['):
                    tags = [t.strip().strip('"\'') for t in tag_line[1:-1].split(',')]
                else:
                    tags = [tag_line.strip()]
        
        # Also check for hashtags in content
        hashtag_pattern = r'#(\w+)'
        hashtags = re.findall(hashtag_pattern, content)
        tags.extend(hashtags)
        
        return list(set(tags))  # Remove duplicates
