#!/usr/bin/env python3
"""
Interactive Enhanced Arabizi Transliterator Tester
Real-time testing tool with position-aware transliteration.
"""

import sys
import os
from enhanced_transliterator import create_enhanced_transliterator


class EnhancedInteractiveTester:
    """Interactive testing interface for the enhanced transliterator."""
    
    def __init__(self, word_mappings_json: str, char_mappings_json: str, position_mappings_json: str):
        """Initialize the tester with JSON files including position mappings."""
        print("🚀 ENHANCED INTERACTIVE ARABIZI TRANSLITERATOR TESTER")
        print("=" * 70)
        
        try:
            # Create enhanced transliterator
            self.transliterator = create_enhanced_transliterator(word_mappings_json, char_mappings_json, position_mappings_json)
            self.stats = self.transliterator.get_stats()
            
            print(f"📊 Loaded Data:")
            print(f"   • Word mappings: {self.stats['word_mappings']:,}")
            print(f"   • Character mappings: {self.stats['character_mappings']}")
            print(f"   • Position mappings:")
            if isinstance(self.stats.get('position_mappings'), dict):
                for pos, count in self.stats['position_mappings'].items():
                    print(f"     - {pos}: {count}")
            print(f"   • Multi-char sequences: {self.stats['multi_char_sequences']}")
            print("")
            
            self.setup_complete = True
            
        except Exception as e:
            print(f"❌ Error setting up enhanced transliterator: {e}")
            self.setup_complete = False
    
    def show_help(self):
        """Show available commands."""
        print("\n📖 AVAILABLE COMMANDS:")
        print("=" * 40)
        print("  📝 Type any Arabizi text to transliterate")
        print("  📊 'stats' - Show transliterator statistics")
        print("  🔍 'search <word>' - Search for mappings")
        print("  📋 'suggestions <word>' - Get multiple suggestions")
        print("  🧪 'test' - Run predefined test cases")
        print("  🎯 'position <word>' - Test position-aware features")
        print("  🔄 'batch' - Enter batch mode for multiple words")
        print("  ❓ 'help' - Show this help")
        print("  🚪 'quit' or 'exit' - Exit the tester")
        print("=" * 40)
    
    def handle_stats(self):
        """Show detailed statistics."""
        stats = self.transliterator.get_stats()
        
        print(f"\n📊 ENHANCED TRANSLITERATOR STATISTICS:")
        print(f"   Word mappings loaded: {stats['word_mappings']:,}")
        print(f"   Character mappings: {stats['character_mappings']}")
        
        if isinstance(stats.get('position_mappings'), dict):
            print(f"   Position mappings:")
            for pos, count in stats['position_mappings'].items():
                print(f"     • {pos}: {count}")
        
        print(f"   Multi-character sequences: {stats['multi_char_sequences']}")
        print(f"   Max sequence length: {stats['max_sequence_length']}")
        print(f"   Results cached: {stats['cached_results']}")
        print(f"   Common prefixes: {stats['common_prefixes']}")
        print(f"   Common suffixes: {stats['common_suffixes']}")
    
    def handle_search(self, query: str):
        """Search for mappings containing the query."""
        if not query.strip():
            print("❌ Please provide a search term")
            return
        
        results = self.transliterator.search_mappings(query.strip())
        
        print(f"\n🔍 SEARCH RESULTS for '{query}':")
        print("-" * 40)
        
        if results["word_mappings"]:
            print(f"📖 Word mappings ({len(results['word_mappings'])}):")
            for mapping in results["word_mappings"][:10]:  # Show first 10
                print(f"   {mapping}")
            if len(results["word_mappings"]) > 10:
                print(f"   ... and {len(results['word_mappings']) - 10} more")
        
        if results["char_mappings"]:
            print(f"🔤 Character mappings ({len(results['char_mappings'])}):")
            for mapping in results["char_mappings"][:10]:
                print(f"   {mapping}")
            if len(results["char_mappings"]) > 10:
                print(f"   ... and {len(results['char_mappings']) - 10} more")
        
        if results["position_mappings"]:
            print(f"🎯 Position mappings ({len(results['position_mappings'])}):")
            for mapping in results["position_mappings"][:10]:
                print(f"   {mapping}")
            if len(results["position_mappings"]) > 10:
                print(f"   ... and {len(results['position_mappings']) - 10} more")
        
        if not any(results.values()):
            print("   No mappings found")
    
    def handle_suggestions(self, word: str):
        """Get multiple suggestions for a word."""
        if not word.strip():
            print("❌ Please provide a word")
            return
        
        word = word.strip()
        suggestions = self.transliterator.get_word_suggestions(word, max_suggestions=8)
        
        print(f"\n💡 ENHANCED SUGGESTIONS for '{word}':")
        print("-" * 50)
        
        for i, (suggestion, confidence, source, position) in enumerate(suggestions, 1):
            source_icon = {"word_mapping": "📖", "position_mapping": "🎯", "no_mapping": "❓"}.get(source, "❓")
            print(f"   {i}. {suggestion:20} {source_icon} (conf: {confidence:.3f}, pos: {position})")
    
    def handle_position_test(self, word: str):
        """Test position-aware features for a specific word."""
        if not word.strip():
            print("❌ Please provide a word")
            return
        
        word = word.strip()
        result = self.transliterator.transliterate_word(word)
        
        print(f"\n🎯 POSITION-AWARE ANALYSIS for '{word}':")
        print("-" * 50)
        print(f"Primary result: {result.primary}")
        print(f"Confidence: {result.confidence:.3f}")
        print(f"Source: {result.source}")
        print(f"Position used: {result.position_used}")
        
        if result.alternatives:
            print(f"Alternatives:")
            for i, alt in enumerate(result.alternatives, 1):
                print(f"   {i}. {alt}")
        
        # Show character-by-character analysis
        print(f"\nCharacter analysis:")
        for i, char in enumerate(word):
            print(f"   Position {i}: '{char}' -> ", end="")
            # This is a simplified analysis - in a full implementation,
            # you'd trace through the actual transliteration process
            if i == 0:
                print("BEGINNING")
            elif i == len(word) - 1:
                print("END")
            else:
                print("MIDDLE")
    
    def handle_test(self):
        """Run predefined test cases including position-aware examples."""
        test_cases = [
            # Position-dependent test cases
            ("marhaba", "Should use word mapping"),
            ("habibti", "End 'i' should be position-aware"),
            ("kifak", "End 'ak' should be position-aware"), 
            ("ahlan", "Beginning 'a' should become أ"),
            ("yalla", "Double consonant + end 'a'"),
            ("wallah", "Beginning 'w' + end 'ah'"),
            ("salam", "Middle positions"),
            ("masa2", "Number in middle + end 'a'"),
            ("alkhabar", "Definite article at beginning"),
            ("bi3tili", "Mixed position mappings"),
            # Traditional test cases
            ("kifak inta?", "Full sentence test"),
            ("shu akhbarak", "Question form"),
            ("yalla nrou7", "Command form"),
            ("masa2 el kheir", "Greeting with article")
        ]
        
        print(f"\n🧪 RUNNING ENHANCED TEST CASES:")
        print("=" * 60)
        
        for test_text, description in test_cases:
            if len(test_text.split()) == 1:
                # Single word - show enhanced result
                result = self.transliterator.transliterate_word(test_text)
                source_icon = {"word_mapping": "📖", "position_mapping": "🎯", "no_mapping": "❓"}.get(result.source, "❓")
                print(f"{source_icon} {test_text:15} → {result.primary:20} (conf: {result.confidence:.3f}) | {description}")
            else:
                # Multiple words - show full text result
                result_text = self.transliterator.transliterate_text(test_text)
                print(f"📝 {test_text:15} → {result_text:20} | {description}")
    
    def handle_batch(self):
        """Enter batch mode for multiple words."""
        print(f"\n📋 ENHANCED BATCH MODE - Enter words separated by commas")
        print("Example: marhaba, kifak, yalla, habibti")
        
        try:
            user_input = input("Words: ").strip()
            if not user_input:
                return
            
            words = [word.strip() for word in user_input.split(',') if word.strip()]
            
            if not words:
                print("❌ No valid words provided")
                return
            
            print(f"\n📋 ENHANCED BATCH RESULTS:")
            print("-" * 70)
            
            results = self.transliterator.batch_transliterate(words)
            
            for word, result in zip(words, results):
                source_icon = {"word_mapping": "📖", "position_mapping": "🎯", "no_mapping": "❓"}.get(result.source, "❓")
                print(f"{source_icon} {word:15} → {result.primary:20} (conf: {result.confidence:.3f}, pos: {result.position_used})")
                
        except KeyboardInterrupt:
            print("\n🚫 Batch mode cancelled")
    
    def handle_transliteration(self, text: str):
        """Handle regular transliteration with enhanced features."""
        # Check if it's a single word or multiple words
        words = text.split()
        
        if len(words) == 1:
            # Single word - show detailed enhanced info
            result = self.transliterator.transliterate_word(text)
            source_icon = {"word_mapping": "📖", "position_mapping": "🎯", "no_mapping": "❓"}.get(result.source, "❓")
            
            print(f"\n✨ ENHANCED RESULT:")
            print(f"   Input: {text}")
            print(f"   Output: {result.primary}")
            print(f"   Source: {source_icon} {result.source}")
            print(f"   Position: {result.position_used}")
            print(f"   Confidence: {result.confidence:.3f}")
            
            if result.alternatives:
                print(f"   Alternatives: {', '.join(result.alternatives[:3])}")
        
        else:
            # Multiple words - show full text result + breakdown
            result = self.transliterator.transliterate_text(text)
            print(f"\n✨ ENHANCED RESULT:")
            print(f"   Input:  {text}")
            print(f"   Output: {result}")
            
            # Also show word-by-word breakdown
            print(f"\n🔍 Word-by-word breakdown:")
            for word in words:
                if word.isalpha():  # Only process actual words
                    word_result = self.transliterator.transliterate_word(word)
                    source_icon = {"word_mapping": "📖", "position_mapping": "🎯", "no_mapping": "❓"}.get(word_result.source, "❓")
                    print(f"   {source_icon} {word:12} → {word_result.primary:15} (pos: {word_result.position_used})")
    
    def run(self):
        """Run the enhanced interactive tester."""
        if not self.setup_complete:
            print("❌ Setup failed. Cannot start interactive mode.")
            return
        
        self.show_help()
        
        print(f"\n🎯 ENHANCED TRANSLITERATOR READY! Type Arabizi text to transliterate:")
        print("💡 Type 'help' for commands or 'quit' to exit")
        print("-" * 70)
        
        while True:
            try:
                # Get user input
                user_input = input("\n> ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                elif user_input.lower() == 'help':
                    self.show_help()
                
                elif user_input.lower() == 'stats':
                    self.handle_stats()
                
                elif user_input.lower().startswith('search '):
                    query = user_input[7:]  # Remove 'search '
                    self.handle_search(query)
                
                elif user_input.lower().startswith('suggestions '):
                    word = user_input[12:]  # Remove 'suggestions '
                    self.handle_suggestions(word)
                
                elif user_input.lower().startswith('position '):
                    word = user_input[9:]  # Remove 'position '
                    self.handle_position_test(word)
                
                elif user_input.lower() == 'test':
                    self.handle_test()
                
                elif user_input.lower() == 'batch':
                    self.handle_batch()
                
                else:
                    # Regular transliteration
                    self.handle_transliteration(user_input)
            
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            
            except Exception as e:
                print(f"❌ Error: {e}")


def main():
    """Main function to run the enhanced interactive tester."""
    if len(sys.argv) < 4:
        print("🧪 ENHANCED INTERACTIVE ARABIZI TRANSLITERATOR TESTER")
        print("=" * 60)
        print("Usage: python test.py <word_mappings.json> <char_mappings.json> <position_mappings.json>")
        print("\nExample:")
        print("python test.py atar.json mappings.json position_mappings.json")
        print("\nThis will start an enhanced interactive session where you can:")
        print("  • Type Arabizi text and see position-aware Arabic output")
        print("  • Test individual words or full sentences")
        print("  • Search for specific mappings including position mappings")
        print("  • Get multiple suggestions with position information")
        print("  • Test position-aware features")
        print("  • Run enhanced batch tests")
        sys.exit(1)
    
    word_mappings_file = sys.argv[1]
    char_mappings_file = sys.argv[2]
    position_mappings_file = sys.argv[3]
    
    # Check if files exist
    files_to_check = [
        (word_mappings_file, "Word mappings"),
        (char_mappings_file, "Character mappings"), 
        (position_mappings_file, "Position mappings")
    ]
    
    for file_path, file_type in files_to_check:
        if not os.path.exists(file_path):
            print(f"❌ {file_type} file not found: {file_path}")
            sys.exit(1)
    
    # Create and run the enhanced tester
    tester = EnhancedInteractiveTester(word_mappings_file, char_mappings_file, position_mappings_file)
    tester.run()


if __name__ == "__main__":
    main()