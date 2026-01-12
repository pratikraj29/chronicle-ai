# Text File Encoding Fix

## Problem
The error `'utf-8' codec can't decode byte 0x92 in position 437: invalid start byte` occurs when text files contain characters that aren't valid UTF-8, such as:

- **Smart quotes** (' ' " ") - common in Microsoft Word documents
- **Em dashes** (—) and en dashes (–)
- **Special characters** from Windows-1252/cp1252 encoding

The byte `0x92` is a right single quotation mark (') in Windows-1252 encoding, but is invalid in UTF-8.

## Solution Implemented

The system now automatically detects and handles multiple text encodings:

1. **Automatic Encoding Detection**: The system tries multiple encodings in order:
   - UTF-8 (standard)
   - UTF-8 with BOM
   - **cp1252 / Windows-1252** (Windows Western European - most common)
   - Latin-1 / ISO-8859-1
   - ASCII

2. **Transparent Fallback**: If UTF-8 fails, the system automatically tries other encodings and logs which one worked.

3. **Updated Modules**:
   - `utils/file_utils.py` - New robust file reading utilities
   - `run_pipeline.py` - Uses robust file reading
   - `main.py` - Uses robust file reading
   - `ingestion/data_loader.py` - Uses robust file reading
   - `app.py` - Updated Streamlit interface

## For Users

### No Action Required
The system now handles encoding issues automatically. You can upload files with:
- Smart quotes from Word documents
- Special characters
- Various text encodings

### If You Want to Prevent the Issue
You can save your text files as UTF-8:

**In Notepad:**
1. File → Save As
2. Encoding dropdown → Select "UTF-8"
3. Save

**In Word:**
1. Save as Plain Text (.txt)
2. Choose "Other encoding" → UTF-8
3. Save

**In VS Code:**
1. Open file
2. Click encoding in bottom-right (e.g., "Windows-1252")
3. Select "Save with Encoding" → UTF-8
4. Save

## Technical Details

The `read_text_file()` function in `utils/file_utils.py`:
- Tries multiple encodings automatically
- Logs which encoding was successful (if not UTF-8)
- Provides clear error messages if all encodings fail
- Handles both uploaded files and pasted text

## Testing

Run the encoding test:
```bash
python test_encoding.py
```

This verifies the system can handle:
- UTF-8 files
- Windows-1252 files (smart quotes)
- Latin-1 files
