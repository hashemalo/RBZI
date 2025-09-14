#!/usr/bin/env python3
"""
Enhanced Position-Aware Arabizi Transliterator
Optimized for real-time transliteration with position-dependent mappings.
"""

import json
import re
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from enum import Enum

class WordPosition(Enum):
    BEGINNING = "beginning"
    MIDDLE = "middle"
    END = "end"
    SINGLE = "single"  # Single character words

@dataclass
class PositionAwareResult:
    """Enhanced transliteration result with position awareness."""
    primary: str
    alternatives: List[str]
    confidence: float
    source: str
    position_used: str
    word_pattern: Optional[str] = None

class EnhancedArabiziTransliterator:
    """Position-aware Arabizi transliterator optimized for real-time usage."""
    
    def __init__(self, word_mappings_json: str, char_mappings_json: str, position_mappings_json: str):
        """Initialize with three JSON files including position mappings."""
        print("🚀 ENHANCED POSITION-AWARE TRANSLITERATOR")
        print("=" * 50)
        
        # Load existing data
        self.word_mappings = self._load_word_mappings(word_mappings_json)
        self.char_mappings = self._load_char_mappings(char_mappings_json)
        
        # Load new position-aware mappings
        self.position_mappings = self._load_position_mappings(position_mappings_json)
        
        print(f"✅ Word mappings: {len(self.word_mappings):,} pairs loaded")
        print(f"✅ Character mappings: {len(self.char_mappings)} sequences loaded")
        print(f"✅ Position mappings: Beginning({len(self.position_mappings.get('beginning', {}))}), "
              f"Middle({len(self.position_mappings.get('middle', {}))}), "
              f"End({len(self.position_mappings.get('end', {}))})")
        
        # Create optimized lookup structures
        self._build_optimized_lookups()
        
        # Cache for performance
        self.cache = {}
        self.word_frequencies = self._calculate_frequencies(word_mappings_json)
        
        print("🎯 Enhanced transliterator ready!\n")
    
    def _load_word_mappings(self, json_path: str) -> Dict[str, str]:
        """Load word mappings from JSON file."""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, dict) and 'word_mappings' in data:
                mappings = data['word_mappings']
            else:
                mappings = data
            
            return {k.lower().strip(): v.strip() for k, v in mappings.items() if isinstance(k, str) and isinstance(v, str)}
        except Exception as e:
            print(f"❌ Error loading word mappings: {e}")
            return {}
    
    def _load_char_mappings(self, json_path: str) -> Dict[str, List[str]]:
        """Load character mappings from JSON file."""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                mappings = json.load(f)
            
            clean_mappings = {}
            for char_seq, arabic_options in mappings.items():
                if isinstance(char_seq, str):
                    char_seq = char_seq.lower().strip()
                    if isinstance(arabic_options, str):
                        arabic_options = [arabic_options]
                    elif isinstance(arabic_options, list):
                        arabic_options = [str(opt).strip() for opt in arabic_options if str(opt).strip()]
                    else:
                        continue
                    
                    if arabic_options:
                        clean_mappings[char_seq] = arabic_options
            
            return clean_mappings
        except Exception as e:
            print(f"❌ Error loading character mappings: {e}")
            return {}
    
    def _load_position_mappings(self, json_path: str) -> Dict:
        """Load position-dependent mappings."""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get('position_mappings', {})
        except Exception as e:
            print(f"❌ Error loading position mappings: {e}")
            return {"beginning": {}, "middle": {}, "end": {}}
    
    def _build_optimized_lookups(self):
        """Build optimized lookup structures for real-time performance."""
        # Sort sequences by length for proper matching (longest first)
        self.char_sequences = sorted(self.char_mappings.keys(), key=len, reverse=True)
        self.position_sequences = {
            pos: sorted(mappings.keys(), key=len, reverse=True)
            for pos, mappings in self.position_mappings.items()
        }
        
        # Build prefix/suffix sets for quick pattern matching
        self.common_prefixes = set()
        self.common_suffixes = set()
        
        # Extract patterns from word mappings
        for arabizi_word in self.word_mappings.keys():
            if len(arabizi_word) >= 2:
                self.common_prefixes.add(arabizi_word[:2])
                self.common_suffixes.add(arabizi_word[-2:])
            if len(arabizi_word) >= 3:
                self.common_prefixes.add(arabizi_word[:3])
                self.common_suffixes.add(arabizi_word[-3:])
    
    def _calculate_frequencies(self, word_mappings_file: str) -> Dict[str, float]:
        """Load frequency data if available."""
        try:
            with open(word_mappings_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, dict) and 'frequency_data' in data:
                freq_data = data['frequency_data']
                return {word.lower().strip(): float(freq) for word, freq in freq_data.items()}
            else:
                # Create uniform frequencies
                if self.word_mappings:
                    uniform_freq = 1.0 / len(self.word_mappings)
                    return {word: uniform_freq for word in self.word_mappings.keys()}
        except Exception:
            pass
        return {}
    
    def _determine_character_position(self, word: str, char_index: int, char_length: int = 1) -> WordPosition:
        """Determine the position of a character/sequence within a word."""
        word_len = len(word)
        
        if word_len == 1 or (char_index == 0 and char_index + char_length == word_len):
            return WordPosition.SINGLE
        elif char_index == 0:
            return WordPosition.BEGINNING
        elif char_index + char_length >= word_len:
            return WordPosition.END
        else:
            return WordPosition.MIDDLE
    
    def _get_position_mappings(self, sequence: str, position: WordPosition) -> List[str]:
        """Get position-appropriate mappings for a sequence."""
        position_key = position.value
        
        # Handle single character words - try beginning mappings first
        if position == WordPosition.SINGLE:
            if sequence.lower() in self.position_mappings.get("beginning", {}):
                return self.position_mappings["beginning"][sequence.lower()]
            elif sequence.lower() in self.position_mappings.get("end", {}):
                return self.position_mappings["end"][sequence.lower()]
        
        # Get position-specific mappings
        if sequence.lower() in self.position_mappings.get(position_key, {}):
            return self.position_mappings[position_key][sequence.lower()]
        
        # Fallback to general character mappings
        if sequence.lower() in self.char_mappings:
            return self.char_mappings[sequence.lower()]
        
        return []
    
    def _apply_context_rules(self, word: str, position: WordPosition, mappings: List[str]) -> Tuple[List[str], float]:
        """Apply context rules to improve mapping selection."""
        confidence_boost = 0.0
        
        # Check for specific Arabic endings with alif
        if position == WordPosition.END and word.lower().endswith(('na', 'ma', 'ha', 'ka', 'la', 'ta', 'sa', 'ba')):
            # Prioritize endings with alif (نا، ما، ها، etc.)
            alif_endings = [m for m in mappings if 'ا' in m]
            if alif_endings:
                mappings = alif_endings + [m for m in mappings if 'ا' not in m]
                confidence_boost += 0.2
        
        # Check for feminine endings
        elif position == WordPosition.END and word.lower().endswith(('a', 'ah', 'eh', 'at')):
            # Prioritize ة and ه for feminine endings
            feminine_mappings = [m for m in mappings if m in ['ة', 'ه']]
            if feminine_mappings:
                mappings = feminine_mappings + [m for m in mappings if m not in feminine_mappings]
                confidence_boost += 0.1
        
        # Check for definite article
        if position == WordPosition.BEGINNING and word.lower().startswith(('al', 'el', 'il')):
            if 'ال' not in mappings:
                mappings = ['ال'] + mappings
            confidence_boost += 0.15
        
        return mappings, confidence_boost
    
    def transliterate_word(self, word: str) -> PositionAwareResult:
        """Enhanced word transliteration with position awareness."""
        original_word = word
        word = word.lower().strip()
        
        # Check cache first
        cache_key = f"enhanced_{word}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Method 1: Direct word mapping (highest confidence)
        if word in self.word_mappings:
            arabic = self.word_mappings[word]
            confidence = 0.95
            
            if word in self.word_frequencies:
                confidence = min(1.0, confidence + self.word_frequencies[word] * 0.05)
            
            result = PositionAwareResult(
                primary=arabic,
                alternatives=[],
                confidence=confidence,
                source="word_mapping",
                position_used="complete_word"
            )
        else:
            # Method 2: Position-aware character/sequence mapping
            transliterations = self._generate_position_aware(word)
            
            if transliterations:
                primary = transliterations[0]
                alternatives = transliterations[1:5]
                confidence = self._calculate_position_confidence(word, primary)
                
                result = PositionAwareResult(
                    primary=primary,
                    alternatives=alternatives,
                    confidence=confidence,
                    source="position_mapping",
                    position_used="mixed"
                )
            else:
                # Fallback
                result = PositionAwareResult(
                    primary=original_word,
                    alternatives=[],
                    confidence=0.1,
                    source="no_mapping",
                    position_used="none"
                )
        
        # Cache the result
        self.cache[cache_key] = result
        return result
    
    def _generate_position_aware(self, word: str) -> List[str]:
        """Generate Arabic text using position-aware character/sequence mappings."""
        
        def generate_recursive(pos: int, current: str, path: List[Tuple[str, str]]) -> List[Tuple[str, List[Tuple[str, str]]]]:
            if pos >= len(word):
                return [(current, path)] if current else []
            
            results = []
            
            # Try position-aware sequences first (longest first, matching position first)
            current_position = self._determine_character_position(word, pos, 1)
            
            # First try sequences that match the current position exactly
            if current_position.value in self.position_sequences:
                for sequence in self.position_sequences[current_position.value]:
                    if word[pos:].startswith(sequence):
                        # Get position-appropriate mappings
                        arabic_options = self._get_position_mappings(sequence, current_position)
                        
                        # Apply context rules
                        arabic_options, confidence_boost = self._apply_context_rules(word, current_position, arabic_options)
                        
                        # Continue recursively for each Arabic option
                        for arabic_char in arabic_options:
                            new_path = path + [(sequence, arabic_char)]
                            sub_results = generate_recursive(pos + len(sequence), current + arabic_char, new_path)
                            results.extend(sub_results)
                        
                        # If we found exact position matches, prioritize them
                        if results:
                            break
            
            # If no exact position matches, try other positions
            if not results:
                for position_type in ["beginning", "middle", "end"]:
                    if position_type == current_position.value or position_type not in self.position_sequences:
                        continue
                        
                    for sequence in self.position_sequences[position_type]:
                        if word[pos:].startswith(sequence):
                            # Get position-appropriate mappings
                            arabic_options = self._get_position_mappings(sequence, current_position)
                            
                            # Apply context rules
                            arabic_options, confidence_boost = self._apply_context_rules(word, current_position, arabic_options)
                            
                            # Continue recursively for each Arabic option
                            for arabic_char in arabic_options:
                                new_path = path + [(sequence, arabic_char)]
                                sub_results = generate_recursive(pos + len(sequence), current + arabic_char, new_path)
                                results.extend(sub_results)
                            
                            # If we found matches for this position, prioritize them
                            if results:
                                break
                    
                    # If we found position-specific matches, don't try other positions
                    if results:
                        break
            
            # Fallback to general character mappings if no position-specific matches
            if not results:
                for sequence in self.char_sequences:
                    if word[pos:].startswith(sequence):
                        arabic_options = self.char_mappings[sequence]
                        
                        for arabic_char in arabic_options:
                            new_path = path + [(sequence, arabic_char)]
                            sub_results = generate_recursive(pos + len(sequence), current + arabic_char, new_path)
                            results.extend(sub_results)
                        
                        if results:
                            break
            
            return results
        
        # Generate all possibilities and extract just the strings
        results_with_paths = generate_recursive(0, "", [])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_results = []
        for result_text, path in results_with_paths:
            if result_text and result_text not in seen:
                seen.add(result_text)
                unique_results.append(result_text)
        
        return unique_results
    
    def _calculate_position_confidence(self, original: str, result: str) -> float:
        """Calculate confidence for position-aware transliteration."""
        if not result or not original:
            return 0.1
        
        confidence = 0.75  # Base confidence for position-aware mapping
        
        # Boost for reasonable length ratio
        length_ratio = len(result) / len(original)
        if 0.4 <= length_ratio <= 2.5:
            confidence += 0.1
        
        # Boost for Arabic characters
        arabic_chars = len([c for c in result if '\u0600' <= c <= '\u06FF'])
        if arabic_chars > 0:
            arabic_ratio = arabic_chars / len(result)
            confidence += arabic_ratio * 0.1
        
        # Boost for common patterns
        if any(original.endswith(suffix) for suffix in ['a', 'ah', 'eh', 'at', 'i', 'y']):
            confidence += 0.05
        
        if any(original.startswith(prefix) for prefix in ['al', 'wa', 'bi', 'li']):
            confidence += 0.05
        
        return max(0.1, min(0.9, confidence))  # Cap at 0.9 (word mappings get 0.95+)
    
    def transliterate_text(self, text: str) -> str:
        """Real-time text transliteration."""
        # Split into tokens preserving punctuation and spaces
        tokens = re.findall(r'\w+|[^\w\s]|\s+', text)
        
        result_tokens = []
        for token in tokens:
            if re.match(r'\w+', token):  # It's a word
                result = self.transliterate_word(token)
                result_tokens.append(result.primary)
            else:  # Punctuation or whitespace
                result_tokens.append(token)
        
        return ''.join(result_tokens)
    
    def get_word_suggestions(self, word: str, max_suggestions: int = 5) -> List[Tuple[str, float, str, str]]:
        """Get enhanced suggestions with position information."""
        result = self.transliterate_word(word)
        
        suggestions = [(result.primary, result.confidence, result.source, result.position_used)]
        
        # Add alternatives
        for alt in result.alternatives[:max_suggestions - 1]:
            suggestions.append((alt, result.confidence * 0.9, result.source, result.position_used))
        
        return suggestions
    
    def batch_transliterate(self, words: List[str]) -> List[PositionAwareResult]:
        """Transliterate multiple words efficiently."""
        return [self.transliterate_word(word) for word in words]
    
    def get_stats(self) -> Dict:
        """Get enhanced statistics including position mappings."""
        return {
            "word_mappings": len(self.word_mappings),
            "character_mappings": len(self.char_mappings),
            "position_mappings": {
                "beginning": len(self.position_mappings.get("beginning", {})),
                "middle": len(self.position_mappings.get("middle", {})),
                "end": len(self.position_mappings.get("end", {}))
            },
            "max_sequence_length": max([len(seq) for seq in self.char_sequences]) if self.char_sequences else 0,
            "multi_char_sequences": len([s for s in self.char_sequences if len(s) > 1]),
            "cached_results": len(self.cache),
            "common_prefixes": len(self.common_prefixes),
            "common_suffixes": len(self.common_suffixes)
        }
    
    def search_mappings(self, query: str) -> Dict[str, List[str]]:
        """Search for mappings containing the query."""
        query = query.lower()
        results = {
            "word_mappings": [],
            "char_mappings": [],
            "position_mappings": []
        }
        
        # Search word mappings
        for arabizi, arabic in self.word_mappings.items():
            if query in arabizi or query in arabic:
                results["word_mappings"].append(f"{arabizi} → {arabic}")
        
        # Search character mappings
        for char_seq, arabic_options in self.char_mappings.items():
            if query in char_seq or any(query in opt for opt in arabic_options):
                results["char_mappings"].append(f"{char_seq} → {arabic_options}")
        
        # Search position mappings
        for position, mappings in self.position_mappings.items():
            for char_seq, arabic_options in mappings.items():
                if query in char_seq or any(query in opt for opt in arabic_options):
                    results["position_mappings"].append(f"{position}: {char_seq} → {arabic_options}")
        
        return results


def create_enhanced_transliterator(word_mappings_json: str, char_mappings_json: str, position_mappings_json: str) -> EnhancedArabiziTransliterator:
    """Create an enhanced position-aware transliterator."""
    return EnhancedArabiziTransliterator(word_mappings_json, char_mappings_json, position_mappings_json)


if __name__ == "__main__":
    # Test the enhanced transliterator
    import sys
    
    if len(sys.argv) < 4:
        print("Usage: python enhanced_transliterator.py <word_mappings.json> <char_mappings.json> <position_mappings.json>")
        sys.exit(1)
    
    word_mappings_file = sys.argv[1]
    char_mappings_file = sys.argv[2]
    position_mappings_file = sys.argv[3]
    
    try:
        # Create enhanced transliterator
        transliterator = create_enhanced_transliterator(word_mappings_file, char_mappings_file, position_mappings_file)
        
        # Test words that demonstrate position-dependent behavior
        test_words = [
            "marhaba",     # Should use word mapping
            "habibti",     # End 'i' should become ي or ة (feminine)
            "kifak",       # End 'a' should become ك
            "ahlan",       # Beginning 'a' should become أ
            "yalla",       # Should handle double 'l' and end 'a'
            "wallah",      # Beginning 'w' and end 'ah'
            "salam",       # Middle and end positions
            "masa2",       # Number in middle, 'a' at end
            "alkhabar",    # Definite article at beginning
            "bi3tili",     # Multiple positions
        ]
        
        print("\n🔤 Position-aware word-by-word results:")
        for word in test_words:
            result = transliterator.transliterate_word(word)
            
            source_icons = {
                "word_mapping": "📖",
                "position_mapping": "🎯", 
                "no_mapping": "❓"
            }
            icon = source_icons.get(result.source, "❓")
            
            print(f"{icon} {word:12} → {result.primary:15} (conf: {result.confidence:.3f}, pos: {result.position_used})")
            
            # Show alternatives if available
            if result.alternatives:
                for alt in result.alternatives[:2]:
                    print(f"   {'':12}   {alt:15} (alternative)")
        
        print(f"\n📝 Real-time text transliteration:")
        sample_text = "marhaba habibti, kifak? masa2 alkhabar"
        result_text = transliterator.transliterate_text(sample_text)
        print(f"Input:  {sample_text}")
        print(f"Output: {result_text}")
        
        print(f"\n✅ Enhanced transliterator test complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}") 