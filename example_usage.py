#!/usr/bin/env python3
"""
Example usage of the Brain System

This script demonstrates how to use the Brain System programmatically.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain_system.core.brain import BrainSystem
from brain_system.core.models import Note
from brain_system.core.tagger import AutoTagger
from brain_system.plugins import PluginManager
from brain_system.plugins.filesystem_plugin import FileSystemPlugin
from datetime import datetime


def main():
    print("=" * 60)
    print("Brain System - Demo")
    print("=" * 60)
    
    # Initialize the brain system
    brain = BrainSystem()
    tagger = AutoTagger()
    plugin_manager = PluginManager()
    
    # Register plugins
    plugin_manager.register_plugin(FileSystemPlugin)
    
    print("\n1. Creating manual notes...")
    print("-" * 60)
    
    # Create some example notes
    note1 = Note(
        id="note_1",
        title="Project Ideas",
        content="I have an idea for a new feature that uses AI to automatically tag notes. This could be a great enhancement to the brain system.",
        source="manual",
        source_id="manual_1",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    note2 = Note(
        id="note_2",
        title="Meeting Notes - Team Sync",
        content="Discussed the roadmap for Q4. Key tasks: implement plugin system, add search functionality, improve tagging. Next meeting scheduled for Friday.",
        source="manual",
        source_id="manual_2",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    note3 = Note(
        id="note_3",
        title="Bug Report",
        content="Found a bug in the search function. When searching for code snippets, the results are not properly ranked. Need to fix this issue.",
        source="manual",
        source_id="manual_3",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    # Auto-tag the notes
    print("\nAuto-tagging notes...")
    for note in [note1, note2, note3]:
        suggested_tags = tagger.analyze(note.content, note.title)
        note.tags = suggested_tags[:5]  # Take top 5 tags
        print(f"  '{note.title}' -> Tags: {', '.join(note.tags)}")
    
    # Add notes to brain
    print("\nAdding notes to brain...")
    for note in [note1, note2, note3]:
        brain.add_note(note)
        print(f"  Added: {note.title}")
    
    print("\n2. Connecting to file system plugin...")
    print("-" * 60)
    
    # Connect to a local directory
    try:
        fs_plugin = plugin_manager.load_plugin('filesystem', {
            'directory': '/workspace',
            'extensions': ['.md', '.txt'],
            'recursive': True
        })
        
        if fs_plugin.connect():
            brain.register_connector('filesystem', fs_plugin)
            print("  ✓ Connected to file system")
            
            # Sync notes from file system
            count = brain.sync_from_source('filesystem')
            print(f"  ✓ Synced {count} notes from file system")
        else:
            print("  ✗ Failed to connect to file system")
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n3. Brain System Statistics")
    print("-" * 60)
    
    stats = brain.get_stats()
    print(f"  Total notes: {stats['total_notes']}")
    print(f"  Brain notes: {stats['total_brain_notes']}")
    print(f"  Tags: {stats['total_tags']}")
    print(f"  Connected sources: {', '.join(stats['connected_sources']) or 'None'}")
    
    if stats['notes_by_source']:
        print("\n  Notes by source:")
        for source, count in stats['notes_by_source'].items():
            print(f"    - {source}: {count}")
    
    print("\n4. Searching notes...")
    print("-" * 60)
    
    # Search for notes
    queries = ["idea", "meeting", "bug"]
    for query in queries:
        results = brain.search_notes(query)
        print(f"\n  Search: '{query}'")
        print(f"  Found {len(results)} result(s):")
        for result in results[:3]:  # Show top 3
            print(f"    - {result.title or 'Untitled'} (from {result.source})")
    
    print("\n5. Listing tags...")
    print("-" * 60)
    
    all_tags = brain.get_all_tags()
    if all_tags:
        print(f"  Available tags: {', '.join([tag.name for tag in all_tags])}")
    else:
        print("  No tags found")
    
    print("\n" + "=" * 60)
    print("Demo completed!")
    print("=" * 60)
    print("\nTo start the API server, run: python main.py")
    print("Then visit http://localhost:8000/docs for interactive API docs")
    

if __name__ == "__main__":
    main()
