# Streamlit Web Interface Guide

## Quick Start

### Launch the Web Interface

```bash
# Windows
run_streamlit.bat

# Unix/Linux/Mac
chmod +x run_streamlit.sh
./run_streamlit.sh

# Or directly
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**

## Features

### 1. **Input Methods**

Choose from three input methods in the sidebar:

#### Use Example Data (Recommended for Testing)
- Pre-loaded narrative about Sarah Martinez and her clean energy company
- Two backstory options:
  - **Consistent Backstory**: Matches the narrative (expected result: 1)
  - **Inconsistent Backstory**: Contradicts the narrative (expected result: 0)
- Perfect for testing the system without any setup

#### Upload Files
- Upload your own `.txt` files
- Navigate → Upload narrative file
- Backstory → Upload backstory file
- Files are processed in-memory (temporary)

#### Paste Text
- Copy and paste text directly
- Left column: Narrative
- Right column: Backstory
- No file management needed

### 2. **Run Classification**

1. Select input method and provide text
2. (Optional) Customize Story ID in sidebar
3. Click **🚀 Run Classification** button
4. Wait 10-30 seconds for processing
5. Results appear automatically

### 3. **Results Display**

#### Main Prediction Box
- **✅ CONSISTENT** (green) - Backstory matches narrative
- **❌ INCONSISTENT** (red) - Backstory contradicts narrative
- Confidence percentage displayed

#### Metrics Dashboard
- **Prediction**: Consistent/Inconsistent
- **Confidence**: Percentage (0-100%)
- **Global Score**: Raw score (-1 to +1)
- **Total Claims**: Number of claims extracted

#### Detailed Statistics
- **Supported Claims**: Claims backed by narrative
- **Contradicted Claims**: Claims that conflict with narrative
- **Neutral Claims**: Claims with insufficient evidence

#### Validation Checks
- Expandable section showing 6 validation checks:
  - ✅ Long-context handling validated
  - ✅ Chunk quality validated
  - ✅ Claim decomposition validated
  - ✅ Retrieval coverage validated
  - ✅ Prediction stability validated
  - ✅ Consistency distribution validated
- Pass/Warning/Fail counts
- Detailed messages for each check

#### Decision Explanation
- Expandable section with full reasoning
- Shows how the decision was made
- Lists all claims and their scores
- Explains contradiction veto logic

#### Raw Results (JSON)
- Complete structured output
- Story ID, prediction, confidence
- All statistics and validation results
- Can be copied for further analysis

## Example Workflow

### Test with Consistent Example

1. Launch app: `run_streamlit.bat`
2. Select "Use Example Data"
3. Choose "Consistent Backstory"
4. Click "Run Classification"
5. **Expected Result**: ✅ CONSISTENT with high confidence (>80%)

### Test with Inconsistent Example

1. Keep "Use Example Data" selected
2. Switch to "Inconsistent Backstory"
3. Click "Run Classification"
4. **Expected Result**: ❌ INCONSISTENT with high confidence (>80%)

### Test with Your Own Data

1. Select "Upload Files" or "Paste Text"
2. Provide your narrative and backstory
3. Set a Story ID (optional)
4. Click "Run Classification"
5. Review results and validation checks

## Understanding Results

### Confidence Levels
- **≥90%**: Very high confidence - clear consistency/inconsistency
- **70-90%**: High confidence - strong evidence
- **50-70%**: Moderate confidence - reasonable decision
- **<50%**: Low confidence - ambiguous case (check validation warnings)

### Global Score
- **> 0.3**: Consistent (prediction = 1)
- **≤ 0.3**: Inconsistent (prediction = 0)
- Range: -1.0 (full contradiction) to +1.0 (full support)

### Validation Checks
- **All Pass**: System working optimally
- **Warnings**: Edge cases, still valid but worth reviewing
- **Failures**: Potential issues (rare, usually in output validation)

## Tips for Best Results

### Narrative Guidelines
- **Length**: 500+ words recommended (can handle 100k+)
- **Content**: Clear factual statements
- **Structure**: Paragraphs help with chunking
- **Format**: Plain text (.txt)

### Backstory Guidelines
- **Length**: 50-500 words typical
- **Claims**: 5-30 specific claims work best
- **Clarity**: Concrete facts (names, dates, places, events)
- **Format**: Plain text (.txt)

### Common Issues

**Issue**: Low confidence (<50%)
- **Cause**: Ambiguous narrative or backstory
- **Solution**: Add more specific details

**Issue**: All neutral claims
- **Cause**: Backstory topics not mentioned in narrative
- **Solution**: Ensure backstory relates to narrative content

**Issue**: Processing takes >60 seconds
- **Cause**: Very long narrative (>100k words)
- **Solution**: Normal for extremely long texts, wait for completion

## Advanced Features

### Validation Details
Click "View Detailed Validation Results" to see:
- Long-context coverage percentage
- Chunk size statistics
- Claim extraction quality
- Evidence retrieval coverage
- Prediction stability metrics

### Decision Explanation
Click "View Decision Explanation" to see:
- Weighted scoring calculation
- Contradiction veto logic
- Individual claim evaluations
- Final decision rationale

### Raw JSON Output
Click "View Raw Results (JSON)" to get:
- Complete structured data
- All metrics and statistics
- Validation report
- Copy-paste ready format

## Keyboard Shortcuts

- **Ctrl+C** (in terminal): Stop the server
- **Ctrl+R** (in browser): Refresh the page
- **F5** (in browser): Reload (clears session)

## Technical Notes

### Performance
- **First run**: ~30 seconds (model loading)
- **Subsequent runs**: ~10-20 seconds
- **Memory usage**: ~500MB-2GB
- **CPU intensive**: Embedding generation

### Browser Compatibility
- Chrome/Edge: Fully supported ✅
- Firefox: Fully supported ✅
- Safari: Fully supported ✅
- Mobile browsers: Limited (desktop recommended)

### Port Configuration
Default port: **8501**

To change port:
```bash
streamlit run app.py --server.port 8502
```

### Network Access
- Local URL: http://localhost:8501
- Network URL: http://YOUR_IP:8501 (for other devices on network)

## Troubleshooting

### App won't start
1. Check virtual environment is activated
2. Verify streamlit is installed: `pip install streamlit`
3. Check port 8501 is available
4. Try: `streamlit run app.py --server.port 8502`

### Import errors
1. Install dependencies: `pip install -r requirements.txt`
2. Restart terminal
3. Reactivate virtual environment

### Slow performance
1. First run is always slower (model download)
2. Long narratives (>50k words) take longer
3. Close other applications to free RAM

### Browser doesn't open
1. Manually open: http://localhost:8501
2. Check firewall settings
3. Try different browser

## Stopping the Server

### Method 1: Terminal
Press **Ctrl+C** in the terminal

### Method 2: Task Manager (Windows)
1. Open Task Manager
2. Find "streamlit" process
3. End task

### Method 3: Command (PowerShell)
```powershell
Stop-Process -Name "streamlit" -Force
```

## Additional Resources

- **Full Documentation**: See README.md
- **CLI Usage**: See run_pipeline.py --help
- **Examples**: See examples/ directory
- **Validation**: See SUBMISSION_CHECKLIST.md

## Support

For issues:
1. Check validation warnings in results
2. Review INSTALLATION.md for setup help
3. Try example data first
4. Check terminal output for errors

---

**Enjoy testing your NLP classification system! 🚀**
