"""
Brain System API

REST API for the Brain System using FastAPI.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn

from brain_system.core.brain import BrainSystem
from brain_system.core.models import Note
from brain_system.plugins import PluginManager
from brain_system.plugins.notion_plugin import NotionPlugin
from brain_system.plugins.filesystem_plugin import FileSystemPlugin


# Pydantic models for API requests/responses
class NoteCreate(BaseModel):
    content: str
    title: Optional[str] = None
    source: str = "manual"
    tags: List[str] = []


class NoteResponse(BaseModel):
    id: str
    content: str
    title: Optional[str]
    source: str
    created_at: str
    updated_at: str
    tags: List[str]


class BrainNoteResponse(BaseModel):
    id: str
    content: str
    title: Optional[str]
    tags: List[Dict[str, Any]]
    related_notes: List[str]
    importance_score: float


class PluginConfig(BaseModel):
    source_type: str
    config: Dict[str, Any]


class SearchQuery(BaseModel):
    query: str
    source: Optional[str] = None


# Initialize components
app = FastAPI(
    title="Brain System API",
    description="Central hub for all your notes and ideas",
    version="1.0.0"
)

brain = BrainSystem()
plugin_manager = PluginManager()

# Register available plugins
plugin_manager.register_plugin(NotionPlugin)
plugin_manager.register_plugin(FileSystemPlugin)


@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "message": "Welcome to Brain System API",
        "version": "1.0.0",
        "endpoints": {
            "notes": "/notes",
            "brain_notes": "/brain-notes",
            "search": "/search",
            "plugins": "/plugins",
            "stats": "/stats"
        }
    }


@app.get("/stats")
async def get_stats():
    """Get brain system statistics"""
    return brain.get_stats()


@app.post("/notes", response_model=NoteResponse)
async def create_note(note_data: NoteCreate):
    """Create a new note manually"""
    import uuid
    from datetime import datetime
    
    note_id = str(uuid.uuid4())
    note = Note(
        id=note_id,
        content=note_data.content,
        title=note_data.title,
        source=note_data.source,
        source_id=note_id,
        tags=note_data.tags,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    brain.add_note(note)
    
    return NoteResponse(
        id=note.id,
        content=note.content,
        title=note.title,
        source=note.source,
        created_at=str(note.created_at),
        updated_at=str(note.updated_at),
        tags=note.tags
    )


@app.get("/notes", response_model=List[NoteResponse])
async def list_notes(source: Optional[str] = None):
    """List all notes, optionally filtered by source"""
    if source:
        notes = [n for n in brain.notes.values() if n.source == source]
    else:
        notes = list(brain.notes.values())
    
    return [
        NoteResponse(
            id=n.id,
            content=n.content,
            title=n.title,
            source=n.source,
            created_at=str(n.created_at),
            updated_at=str(n.updated_at),
            tags=n.tags
        )
        for n in notes
    ]


@app.get("/notes/{note_id}", response_model=NoteResponse)
async def get_note(note_id: str):
    """Get a specific note by ID"""
    note = brain.get_note(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    return NoteResponse(
        id=note.id,
        content=note.content,
        title=note.title,
        source=note.source,
        created_at=str(note.created_at),
        updated_at=str(note.updated_at),
        tags=note.tags
    )


@app.get("/brain-notes", response_model=List[BrainNoteResponse])
async def list_brain_notes():
    """List all brain notes (aggregated notes)"""
    brain_notes = list(brain.brain_notes.values())
    
    return [
        BrainNoteResponse(
            id=bn.id,
            content=bn.content,
            title=bn.title,
            tags=[{'id': t.id, 'name': t.name} for t in bn.tags],
            related_notes=bn.related_notes,
            importance_score=bn.importance_score
        )
        for bn in brain_notes
    ]


@app.get("/brain-notes/{brain_note_id}", response_model=BrainNoteResponse)
async def get_brain_note(brain_note_id: str):
    """Get a specific brain note by ID"""
    brain_note = brain.get_brain_note(brain_note_id)
    if not brain_note:
        raise HTTPException(status_code=404, detail="Brain note not found")
    
    return BrainNoteResponse(
        id=brain_note.id,
        content=brain_note.content,
        title=brain_note.title,
        tags=[{'id': t.id, 'name': t.name} for t in brain_note.tags],
        related_notes=brain_note.related_notes,
        importance_score=brain_note.importance_score
    )


@app.post("/search")
async def search_notes(search: SearchQuery):
    """Search notes by query"""
    results = brain.search_notes(search.query, search.source)
    
    return {
        "query": search.query,
        "results": [
            {
                "id": n.id,
                "title": n.title,
                "source": n.source,
                "snippet": n.content[:200] + "..." if len(n.content) > 200 else n.content
            }
            for n in results
        ],
        "count": len(results)
    }


@app.get("/tags")
async def list_tags():
    """List all tags"""
    tags = brain.get_all_tags()
    return {
        "tags": [
            {"id": t.id, "name": t.name, "note_count": t.note_count}
            for t in tags
        ]
    }


@app.get("/tags/{tag_name}/notes")
async def get_notes_by_tag(tag_name: str):
    """Get all notes with a specific tag"""
    brain_notes = brain.get_notes_by_tag(tag_name)
    
    return {
        "tag": tag_name,
        "notes": [
            {
                "id": bn.id,
                "title": bn.title,
                "content_preview": bn.content[:200]
            }
            for bn in brain_notes
        ],
        "count": len(brain_notes)
    }


@app.get("/plugins")
async def list_plugins():
    """List all available plugins"""
    return {
        "available": plugin_manager.list_available_plugins(),
        "loaded": plugin_manager.list_loaded_plugins()
    }


@app.post("/plugins/connect")
async def connect_plugin(plugin_config: PluginConfig):
    """Connect a new plugin"""
    try:
        plugin = plugin_manager.load_plugin(
            plugin_config.source_type,
            plugin_config.config
        )
        
        if plugin.connect():
            brain.register_connector(plugin_config.source_type, plugin)
            return {
                "success": True,
                "message": f"Successfully connected to {plugin_config.source_type}",
                "plugin": plugin_config.source_type
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to connect to {plugin_config.source_type}"
            )
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/plugins/sync/{source_type}")
async def sync_plugin(source_type: str):
    """Sync notes from a connected plugin"""
    try:
        count = brain.sync_from_source(source_type)
        return {
            "success": True,
            "source": source_type,
            "notes_synced": count
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/plugins/{source_type}")
async def disconnect_plugin(source_type: str):
    """Disconnect a plugin"""
    try:
        plugin_manager.unload_plugin(source_type)
        return {
            "success": True,
            "message": f"Disconnected from {source_type}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def main():
    """Run the API server"""
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
