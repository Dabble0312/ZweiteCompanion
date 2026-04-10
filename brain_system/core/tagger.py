"""
Automatic Tagging System

Analyzes note content and automatically suggests or applies tags.
"""

import re
from typing import List, Dict, Set
from collections import Counter


class AutoTagger:
    """
    Automatically generates tags for notes based on content analysis.
    """
    
    def __init__(self):
        # Common keywords that suggest specific tags
        self.keyword_patterns = {
            'idea': ['idea', 'concept', 'thought', 'notion', 'hypothesis'],
            'task': ['task', 'todo', 'action', 'do', 'complete', 'finish'],
            'meeting': ['meeting', 'call', 'discussion', 'sync', 'standup'],
            'project': ['project', 'initiative', 'effort', 'workstream'],
            'research': ['research', 'study', 'investigate', 'explore', 'learn'],
            'code': ['code', 'function', 'method', 'class', 'api', 'endpoint'],
            'design': ['design', 'ui', 'ux', 'mockup', 'wireframe', 'prototype'],
            'bug': ['bug', 'issue', 'error', 'problem', 'fix', 'defect'],
            'feature': ['feature', 'enhancement', 'improvement', 'capability'],
            'documentation': ['doc', 'documentation', 'guide', 'manual', 'instructions']
        }
        
        # Custom patterns that users can add
        self.custom_patterns: Dict[str, List[str]] = {}
        
        # Stop words to ignore
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'must', 'shall', 'can', 'need'
        }
    
    def analyze(self, content: str, title: str = None) -> List[str]:
        """
        Analyze content and return suggested tags.
        
        Args:
            content: Note content
            title: Optional note title
            
        Returns:
            List of suggested tag names
        """
        tags = set()
        text = (title + ' ' + content) if title else content
        text_lower = text.lower()
        
        # Check keyword patterns
        for tag, keywords in self.keyword_patterns.items():
            for keyword in keywords:
                if keyword in text_lower:
                    tags.add(tag)
                    break
        
        # Check custom patterns
        for tag, keywords in self.custom_patterns.items():
            for keyword in keywords:
                if keyword in text_lower:
                    tags.add(tag)
                    break
        
        # Extract hashtags if present
        hashtag_pattern = r'#(\w+)'
        hashtags = re.findall(hashtag_pattern, text)
        tags.update(hashtags)
        
        # Extract important words (simple frequency-based approach)
        important_words = self._extract_important_words(text)
        tags.update(important_words)
        
        return list(tags)
    
    def _extract_important_words(self, text: str, max_words: int = 5) -> List[str]:
        """
        Extract potentially important words from text.
        Simple implementation based on word frequency.
        """
        # Remove punctuation and split into words
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out stop words and short words
        filtered_words = [
            word for word in words 
            if word not in self.stop_words and len(word) > 3
        ]
        
        # Count word frequencies
        word_counts = Counter(filtered_words)
        
        # Return top words as potential tags
        top_words = [word for word, count in word_counts.most_common(max_words)]
        
        return top_words
    
    def add_custom_pattern(self, tag: str, keywords: List[str]):
        """
        Add a custom tagging pattern.
        
        Args:
            tag: Tag name to apply
            keywords: List of keywords that trigger this tag
        """
        self.custom_patterns[tag] = keywords
    
    def remove_custom_pattern(self, tag: str):
        """Remove a custom tagging pattern"""
        if tag in self.custom_patterns:
            del self.custom_patterns[tag]
    
    def get_all_patterns(self) -> Dict[str, List[str]]:
        """Get all tagging patterns (built-in and custom)"""
        all_patterns = dict(self.keyword_patterns)
        all_patterns.update(self.custom_patterns)
        return all_patterns
