"""
Data models for the Brain System
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class Note(BaseModel):
    """Base note model representing a note from any source"""
    id: str
    content: str
    title: Optional[str] = None
    source: str  # e.g., 'notion', 'evernote', 'obsidian'
    source_id: str  # Original ID in the source system
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    links: List[str] = Field(default_factory=list)  # Links to other notes


class Tag(BaseModel):
    """Tag model for categorizing notes"""
    id: str
    name: str
    description: Optional[str] = None
    color: Optional[str] = "#007bff"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    note_count: int = 0


class BrainNote(BaseModel):
    """Enhanced note model with brain-specific features"""
    id: str
    content: str
    title: Optional[str] = None
    source_notes: List[Note] = Field(default_factory=list)  # Original notes from different sources
    tags: List[Tag] = Field(default_factory=list)
    related_notes: List[str] = Field(default_factory=list)  # IDs of related notes
    importance_score: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    summary: Optional[str] = None
    
    class Config:
        arbitrary_types_allowed = True
