"""
Test the robust file reading with various encodings.
"""

from utils.file_utils import read_text_file
from pathlib import Path
import tempfile

def test_encoding_handling():
    """Test that the system can handle various text encodings."""
    
    # Test 1: UTF-8 (should work fine)
    print("Test 1: UTF-8 encoding")
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
        f.write("This is a test with UTF-8 characters: café, naïve, résumé")
        utf8_file = f.name
    
    try:
        text = read_text_file(utf8_file)
        print(f"✓ Successfully read UTF-8 file: {text[:50]}...")
    finally:
        Path(utf8_file).unlink()
    
    # Test 2: Windows-1252 (common issue - smart quotes)
    print("\nTest 2: Windows-1252 encoding (smart quotes)")
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.txt', delete=False) as f:
        # Write text with Windows-1252 smart quotes (byte 0x92 is right single quote in cp1252)
        text_with_smart_quotes = "Sarah's backstory included her parents' influence."
        f.write(text_with_smart_quotes.encode('cp1252'))
        cp1252_file = f.name
    
    try:
        text = read_text_file(cp1252_file)
        print(f"✓ Successfully read cp1252 file: {text[:50]}...")
    finally:
        Path(cp1252_file).unlink()
    
    # Test 3: Latin-1
    print("\nTest 3: Latin-1 encoding")
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='latin-1') as f:
        f.write("Text with Latin-1 characters: ñ, é, ü")
        latin1_file = f.name
    
    try:
        text = read_text_file(latin1_file)
        print(f"✓ Successfully read Latin-1 file: {text[:50]}...")
    finally:
        Path(latin1_file).unlink()
    
    print("\n✅ All encoding tests passed!")
    print("The system can now handle files with various encodings including:")
    print("  - UTF-8")
    print("  - Windows-1252/cp1252 (smart quotes, etc.)")
    print("  - Latin-1/ISO-8859-1")

if __name__ == '__main__':
    test_encoding_handling()
