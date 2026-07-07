# 🧠 Training Data Curation Bot - Manual Workflow Guide

## Table of Contents
1. [Quick Start](#quick-start)
2. [CLI Commands](#cli-commands)
3. [Data Processing Workflows](#data-processing-workflows)
4. [Configuration Guide](#configuration-guide)
5. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Prerequisites
- Python 3.9+ with virtual environment activated
- Dependencies installed (run `.\setup.ps1`)
- Located in: `C:\Users\ASUS\Downloads\training-data-bot\training-data-bot`

### Activate Virtual Environment (PowerShell)
```powershell
.\.venv\Scripts\Activate.ps1
```

### Basic Commands Format
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli [COMMAND] [OPTIONS]
```

---

## CLI Commands

### 1. **Check Bot Status**
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli status
```
**What it shows:**
- Number of documents loaded
- Number of datasets created
- Active jobs count
- System health status

**Output Example:**
```
🧠 Training Data Bot Status
┌─────────────────┬───────┬─────────────────┐
│ Component       │ Count │ Details         │
├─────────────────┼───────┼─────────────────┤
│ Documents       │ 0     │ Size: 0.0 B     │
│ Datasets        │ 0     │ Examples: 0     │
│ Active Jobs     │ 0     │ Total: 0        │
└─────────────────┴───────┴─────────────────┘
```

---

### 2. **View Configuration**
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli config
```
**Shows:**
- Environment (development/production)
- Processing parameters (max workers, chunk size)
- Quality thresholds
- Storage location
- Database path

---

### 3. **List Available Task Templates**
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli templates
```
**Available Task Types:**
- `qa_generation` - Question & Answer pairs
- `classification` - Text classification labels
- `summarization` - Text summaries
- `ner` - Named Entity Recognition
- `red_team` - Adversarial examples

---

### 4. **Generate Training Data (Single File)**

#### Q&A Generation
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate qa `
  --input-file sample_data/machine_learning_basics.txt `
  --output-file outputs/qa_results.jsonl `
  --num-examples 5
```

**Parameters:**
- `--input-file`: Path to input document
- `--output-file`: Path to save results (JSONL format)
- `--num-examples`: Number of examples to generate (optional)

**Output Format (JSONL):**
```json
{
  "input": "Document text content...",
  "output": "Q: Question?\nA: Answer...",
  "task_type": "qa_generation",
  "id": "unique-id",
  "metadata": {
    "source_document_id": "doc-id",
    "quality_scores": {},
    "quality_approved": true
  }
}
```

#### Classification
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate classification `
  --input-file sample_data/machine_learning_basics.txt `
  --output-file outputs/classification.jsonl
```

#### Summarization
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate summarization `
  --input-file sample_data/healthcare_ai.txt `
  --output-file outputs/summaries.jsonl
```

#### Named Entity Recognition (NER)
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate ner `
  --input-file sample_data/machine_learning_basics.txt `
  --output-file outputs/entities.jsonl
```

#### Red Teaming (Adversarial)
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate red_team `
  --input-file sample_data/machine_learning_basics.txt `
  --output-file outputs/adversarial.jsonl
```

---

### 5. **Batch Process Multiple Files**
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli process `
  --source-dir sample_data `
  --output-dir outputs `
  --task-type qa_generation
```

**Parameters:**
- `--source-dir`: Directory containing input files
- `--output-dir`: Directory to save results
- `--task-type`: Type of task (qa_generation, classification, etc.)

**What it does:**
1. Finds all supported files in source-dir (PDF, DOCX, TXT, MD, HTML, CSV, JSON)
2. Processes each file with the specified task type
3. Generates dataset with unique ID
4. Exports to JSONL in output-dir

---

### 6. **Evaluate Quality**
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli evaluate `
  --dataset-file outputs/qa_results.jsonl `
  --output-report outputs/quality_report.html
```

**Evaluates:**
- Toxicity levels
- Bias detection
- Semantic similarity
- Diversity metrics
- Coherence scores

**Output:** HTML report with visualizations

---

### 7. **Launch Dashboard**
```powershell
& ".\.venv\Scripts\python.exe" -m streamlit run src/training_data_bot/dashboard/app.py
```

**Dashboard Features:**
- File upload interface
- Real-time processing
- Quality metrics visualization
- Dataset management
- Export options

**Access at:** `http://localhost:8501`

---

## Data Processing Workflows

### Workflow 1: Process Single Document → Generate Q&A → View Results

```powershell
# Step 1: Generate Q&A from machine learning file
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate qa `
  --input-file sample_data/machine_learning_basics.txt `
  --output-file outputs/ml_qa.jsonl

# Step 2: View the generated file
type outputs\ml_qa.jsonl | ConvertFrom-Json | Select-Object input, output

# Step 3: Evaluate quality
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli evaluate `
  --dataset-file outputs/ml_qa.jsonl `
  --output-report outputs/ml_quality_report.html
```

---

### Workflow 2: Batch Process All Sample Data

```powershell
# Process all files with Q&A generation
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli process `
  --source-dir sample_data `
  --output-dir outputs `
  --task-type qa_generation

# Check status
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli status

# View generated datasets
Get-ChildItem outputs\*.jsonl | Select-Object Name, Length
```

---

### Workflow 3: Multiple Task Types from Same Source

```powershell
# Generate Q&A
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate qa `
  --input-file sample_data/healthcare_ai.txt `
  --output-file outputs/health_qa.jsonl

# Generate Classification
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate classification `
  --input-file sample_data/healthcare_ai.txt `
  --output-file outputs/health_classification.jsonl

# Generate Summarization
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate summarization `
  --input-file sample_data/healthcare_ai.txt `
  --output-file outputs/health_summaries.jsonl

# Evaluate all
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli evaluate `
  --dataset-file outputs/health_qa.jsonl `
  --output-report outputs/health_qa_report.html
```

---

### Workflow 4: Custom File Processing

```powershell
# 1. Create sample document
@"
Your custom text content here...
Add as much content as needed.
The bot will process it automatically.
"@ | Out-File -FilePath outputs/custom_document.txt

# 2. Generate training data
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate qa `
  --input-file outputs/custom_document.txt `
  --output-file outputs/custom_qa.jsonl `
  --num-examples 3

# 3. View results
type outputs\custom_qa.jsonl
```

---

## Configuration Guide

### Environment Variables (.env)

Create or edit `.env` file in project root:

```bash
# Required for real AI generation
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Alternative AI providers
ANTHROPIC_API_KEY=your_anthropic_key_here

# Optional: Web scraping (professional)
DECODO_USERNAME=your_username
DECODO_PASSWORD=your_password
DECODO_BASIC_AUTH=your_encoded_token

# Optional: Performance tuning
MAX_WORKERS=4          # Number of parallel processing threads
CHUNK_SIZE=1000        # Document chunk size
CHUNK_OVERLAP=200      # Overlap between chunks
BATCH_SIZE=10          # Batch processing size
QUALITY_THRESHOLD=0.7  # Minimum quality score

# Storage configuration
LOG_LEVEL=INFO         # DEBUG, INFO, WARNING, ERROR
DEBUG_MODE=false       # Enable detailed logging
```

### Setting API Keys (Secure Method)

```powershell
# Run the secure setup script
.\set_api_key.ps1

# This will:
# - Securely prompt for your API key (input hidden)
# - Save to .env file
# - Not expose key in terminal history
```

---

## Troubleshooting

### Issue 1: Virtual Environment Not Found
```powershell
# Error: '.\.venv\Scripts\python.exe' not found

# Solution: Create and activate venv
.\setup.ps1
```

### Issue 2: Module Not Found Error
```
ModuleNotFoundError: No module named 'training_data_bot'

# Solution: Reinstall package
& ".\.venv\Scripts\pip.exe" install -e .
```

### Issue 3: Dashboard Won't Start
```powershell
# Error: Port already in use

# Solution: Use different port
& ".\.venv\Scripts\python.exe" -m streamlit run src/training_data_bot/dashboard/app.py `
  --server.port 8502 `
  --server.address 127.0.0.1
```

### Issue 4: No API Keys Found (Simulation Mode)
```
No AI API keys found, using simulation mode

# This is normal! To enable real AI:
# 1. Add OPENAI_API_KEY to .env
# 2. Restart the bot
```

### Issue 5: File Not Found
```powershell
# Error: FileNotFoundError: sample_data/file.txt

# Solution: Check file exists and use correct path
Get-ChildItem sample_data\
Get-ChildItem outputs\
```

### Issue 6: Clear Output Cache
```powershell
# Delete previous outputs to start fresh
Remove-Item outputs\*.jsonl -Force

# Or delete entire outputs folder
Remove-Item outputs\ -Recurse -Force
New-Item -ItemType Directory -Path outputs | Out-Null
```

---

## Common Commands Reference

| Task | Command |
|------|---------|
| Check status | `cli status` |
| View config | `cli config` |
| List templates | `cli templates` |
| Generate Q&A | `cli generate qa --input-file FILE --output-file OUT` |
| Batch process | `cli process --source-dir DIR --output-dir OUT --task-type TYPE` |
| Evaluate quality | `cli evaluate --dataset-file FILE --output-report OUT` |
| Start dashboard | `streamlit run src/training_data_bot/dashboard/app.py` |

---

## Sample Data Files

Located in `sample_data/`:
- `machine_learning_basics.txt` - 3000+ word ML tutorial
- `healthcare_ai.txt` - 2000+ word healthcare AI content

Use these for testing and learning.

---

## Output Files

All results saved in `outputs/`:
- `*.jsonl` - Training datasets (one JSON object per line)
- `*_report.html` - Quality evaluation reports
- `dataset_[ID].jsonl` - Batch processing results

---

## Tips & Best Practices

### 1. **Start Small**
```powershell
# Test with small num-examples first
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate qa `
  --input-file sample_data/machine_learning_basics.txt `
  --output-file outputs/test.jsonl `
  --num-examples 1
```

### 2. **Check Status Between Operations**
```powershell
# Always verify state
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli status
```

### 3. **Validate Output Format**
```powershell
# Verify JSONL is valid
$content = Get-Content outputs/qa_results.jsonl | ConvertFrom-Json
$content | Select-Object task_type, id | Format-Table
```

### 4. **Batch Important Operations**
```powershell
# Process all at once rather than individually
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli process `
  --source-dir sample_data `
  --output-dir outputs `
  --task-type qa_generation
```

### 5. **Keep Backup of .env**
```powershell
# Backup sensitive configuration
Copy-Item .env .env.backup
```

---

## Next Steps

1. **Try generating Q&A:** Run `cli generate qa` with sample data
2. **Explore different tasks:** Try classification, summarization, NER
3. **Add API keys:** Enable real AI by configuring .env
4. **Process custom data:** Upload your own documents
5. **Evaluate quality:** Generate quality reports on datasets
6. **Use dashboard:** Explore the web interface at http://localhost:8501

---

## Getting Help

### View Help for Any Command
```powershell
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli --help
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli generate --help
& ".\.venv\Scripts\python.exe" -m training_data_bot.cli process --help
```

### Check Logs
```powershell
# Logs appear in console output
# Look for timestamps and [LEVEL] markers (INFO, WARNING, ERROR)
```

### Project Root Structure
```
training-data-bot/
├── sample_data/         # Sample input files
├── outputs/             # Generated datasets
├── src/                 # Source code
├── .env                 # Configuration file
├── requirements.txt     # Python dependencies
└── setup.ps1           # Setup script
```

---

**Ready to curate training data? Start with a simple command above!** 🚀
