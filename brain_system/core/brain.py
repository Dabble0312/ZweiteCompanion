"""
Brain System - Core logic for managing notes and ideas
"""

import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any
from .models import Note, BrainNote, Tag


class BrainSystem:
    """
    Central brain system that aggregates and manages notes from multiple sources.
    """
    
    def __init__(self):
        self.notes: Dict[str, Note] = {}
        self.brain_notes: Dict[str, BrainNote] = {}
        self.tags: Dict[str, Tag] = {}
        self.source_connectors: Dict[str, Any] = {}
        
    def add_note(self, note: Note) -> str:
        """
        Add a new note to the brain system.
        
        Args:
            note: Note object to add
            
        Returns:
            str: ID of the added note
        """
        self.notes[note.id] = note
        
        # Check if we should merge with existing brain note or create new one
        brain_note = self._find_or_create_brain_note(note)
        
        return note.id
    
    def _find_or_create_brain_note(self, note: Note) -> BrainNote:
        """
        Find an existing brain note to merge with or create a new one.
        Uses simple similarity based on title and content.
        """
        # Simple duplicate detection based on title
        if note.title:
            for brain_note in self.brain_notes.values():
                if brain_note.title == note.title:
                    # Merge with existing note
                    brain_note.source_notes.append(note)
                    brain_note.updated_at = datetime.utcnow()
                    self._update_tags(brain_note, note)
                    return brain_note
        
        # Create new brain note
        brain_note_id = str(uuid.uuid4())
        brain_note = BrainNote(
            id=brain_note_id,
            content=note.content,
            title=note.title,
            source_notes=[note],
            tags=[],
            related_notes=[]
        )
        
        self.brain_notes[brain_note_id] = brain_note
        return brain_note
    
    def _update_tags(self, brain_note: BrainNote, note: Note):
        """Update brain note tags based on incoming note tags"""
        for tag_name in note.tags:
            if tag_name not in [tag.name for tag in brain_note.tags]:
                tag_id = str(uuid.uuid4())
                tag = Tag(id=tag_id, name=tag_name)
                brain_note.tags.append(tag)
                
                # Update global tag index
                if tag_name not in self.tags:
                    self.tags[tag_name] = tag
    
    def get_note(self, note_id: str) -> Optional[Note]:
        """Get a note by ID"""
        return self.notes.get(note_id)
    
    def get_brain_note(self, brain_note_id: str) -> Optional[BrainNote]:
        """Get a brain note by ID"""
        return self.brain_notes.get(brain_note_id)
    
    def search_notes(self, query: str, source: Optional[str] = None) -> List[Note]:
        """
        Search notes by content or title.
        
        Args:
            query: Search query string
            source: Optional filter by source
            
        Returns:
            List of matching notes
        """
        results = []
        query_lower = query.lower()
        
        for note in self.notes.values():
            if source and note.source != source:
                continue
                
            if (query_lower in note.content.lower() or 
                (note.title and query_lower in note.title.lower())):
                results.append(note)
        
        return results
    
    def search_brain_notes(self, query: str) -> List[BrainNote]:
        """Search brain notes by content, title, or tags"""
        results = []
        query_lower = query.lower()
        
        for brain_note in self.brain_notes.values():
            match = False
            
            if brain_note.title and query_lower in brain_note.title.lower():
                match = True
            elif query_lower in brain_note.content.lower():
                match = True
            elif any(query_lower in tag.name.lower() for tag in brain_note.tags):
                match = True
            
            if match:
                results.append(brain_note)
        
        return results
    
    def get_all_tags(self) -> List[Tag]:
        """Get all tags"""
        return list(self.tags.values())
    
    def get_notes_by_tag(self, tag_name: str) -> List[BrainNote]:
        """Get all brain notes with a specific tag"""
        results = []
        for brain_note in self.brain_notes.values():
            if any(tag.name == tag_name for tag in brain_note.tags):
                results.append(brain_note)
        return results
    
    def register_connector(self, source: str, connector: Any):
        """Register a connector for a note-taking source"""
        self.source_connectors[source] = connector
    
    def sync_from_source(self, source: str) -> int:
        """
        Sync notes from a registered source.
        
        Args:
            source: Source identifier
            
        Returns:
            int: Number of notes synced
        """
        if source not in self.source_connectors:
            raise ValueError(f"No connector registered for source: {source}")
        
        connector = self.source_connectors[source]
        new_notes = connector.fetch_notes()
        
        count = 0
        for note_data in new_notes:
            note = Note(**note_data)
            if note.id not in self.notes:
                self.add_note(note)
                count += 1
        
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the brain system"""
        return {
            'total_notes': len(self.notes),
            'total_brain_notes': len(self.brain_notes),
            'total_tags': len(self.tags),
            'connected_sources': list(self.source_connectors.keys()),
            'notes_by_source': self._count_notes_by_source()
        }
    
    def _count_notes_by_source(self) -> Dict[str, int]:
        """Count notes grouped by source"""
        counts = {}
        for note in self.notes.values():
            counts[note.source] = counts.get(note.source, 0) + 1
        return counts
