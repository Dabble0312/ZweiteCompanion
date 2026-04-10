# Brain System - Central Note Hub

A plugin-based brain system that aggregates notes and ideas from multiple note-taking applications.

## Features

- **Plugin Architecture**: Connect any note-taking app (Notion, Evernote, Obsidian, etc.)
- **Unified Storage**: All notes stored in one central location
- **Smart Tagging**: Automatic categorization and linking of ideas
- **Search & Discovery**: Find connections between notes across different sources
- **Real-time Sync**: Keep your brain updated as you take notes
- **REST API**: Full-featured API for integration with other tools

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the demo to see the brain system in action
python example_usage.py

# Run the brain system API server
python main.py
```

Once the server is running:
- API available at: http://localhost:8000
- Interactive docs at: http://localhost:8000/docs

## Connecting Note-Taking Apps

The Brain System comes with built-in plugins for:

### 1. Notion
```python
# Via API
POST /plugins/connect
{
    "source_type": "notion",
    "config": {
        "api_key": "your_notion_api_key",
        "database_id": "optional_database_id"
    }
}

# Then sync
POST /plugins/sync/notion
```

### 2. Local Files (Markdown/TXT)
```python
# Via API
POST /plugins/connect
{
    "source_type": "filesystem",
    "config": {
        "directory": "/path/to/your/notes",
        "extensions": [".md", ".txt"],
        "recursive": true
    }
}

# Then sync
POST /plugins/sync/filesystem
```

### 3. Custom Plugins

Create your own plugin for any note-taking app! See [PLUGIN_GUIDE.md](PLUGIN_GUIDE.md) for detailed instructions.

## API Endpoints

### Notes
- `GET /notes` - List all notes
- `POST /notes` - Create a new note
- `GET /notes/{id}` - Get a specific note

### Brain Notes (Aggregated)
- `GET /brain-notes` - List all aggregated brain notes
- `GET /brain-notes/{id}` - Get a specific brain note

### Search
- `POST /search` - Search notes by query

### Tags
- `GET /tags` - List all tags
- `GET /tags/{tag_name}/notes` - Get notes by tag

### Plugins
- `GET /plugins` - List available plugins
- `POST /plugins/connect` - Connect a new plugin
- `POST /plugins/sync/{source}` - Sync notes from a plugin
- `DELETE /plugins/{source}` - Disconnect a plugin

### Stats
- `GET /stats` - Get brain system statistics

## Architecture

```
brain_system/
├── core/           # Core brain logic
│   ├── models.py   # Data models
│   ├── brain.py    # Main brain system
│   └── tagger.py   # Auto-tagging system
├── plugins/        # Note-taking app connectors
│   ├── __init__.py       # Plugin base classes
│   ├── notion_plugin.py  # Notion integration
│   └── filesystem_plugin.py # Local file monitoring
├── api/            # REST API endpoints
│   └── main.py     # FastAPI application
├── storage/        # Persistent storage (future)
└── web/            # Web interface (future)
```

## Example Usage

### Programmatically

```python
from brain_system.core.brain import BrainSystem
from brain_system.core.models import Note
from datetime import datetime

# Initialize brain
brain = BrainSystem()

# Add a note
note = Note(
    id="unique_id",
    title="My Idea",
    content="This is a brilliant idea...",
    source="manual",
    source_id="1",
    created_at=datetime.utcnow(),
    updated_at=datetime.utcnow()
)

brain.add_note(note)

# Search notes
results = brain.search_notes("brilliant")
for result in results:
    print(f"Found: {result.title}")

# Get stats
stats = brain.get_stats()
print(f"Total notes: {stats['total_notes']}")
```

### Via API

```bash
# Create a note
curl -X POST http://localhost:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "My Idea", "content": "This is brilliant..."}'

# Search notes
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "brilliant"}'

# Get stats
curl http://localhost:8000/stats
```

## Creating Custom Plugins

Want to connect your favorite note-taking app? It's easy!

1. Inherit from `BasePlugin` class
2. Implement required methods: `connect()`, `disconnect()`, `fetch_notes()`, `test_connection()`
3. Register your plugin
4. Start syncing!

See [PLUGIN_GUIDE.md](PLUGIN_GUIDE.md) for a complete guide.

## Roadmap

- [ ] Persistent storage (SQLite/PostgreSQL)
- [ ] Web UI for browsing and managing notes
- [ ] Advanced search with full-text indexing
- [ ] AI-powered note linking and suggestions
- [ ] More built-in plugins (Evernote, OneNote, Google Keep, etc.)
- [ ] Real-time synchronization
- [ ] Note versioning and history
- [ ] Export capabilities (PDF, Markdown, etc.)

## License

MIT License - Feel free to use and modify!
