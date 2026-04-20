# 🚀 DIAPREDICT - Complete Deployment Guide

## 📋 System Requirements

### Minimum Requirements:
- **OS**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **RAM**: 4 GB minimum (8 GB recommended)
- **Storage**: 5 GB free space
- **Processor**: Intel i3 or equivalent (i5+ recommended)
- **Internet**: Required for initial setup only

### Software Requirements:
- **Python**: 3.8 or higher
- **Ollama**: Latest version
- **Git**: (optional, for cloning)

---

## 📦 Project Files Overview

### Essential Files (DO NOT DELETE):
```
Smart diapredict/
├── agents.py                    # AI agent system (4 chatbots)
├── app.py                       # Main Streamlit application
├── check_ollama.py             # System validation script
├── diabetes.csv                # Training dataset (Pima Indians)
├── diabetes_xgb_model.pkl      # Trained ML model
├── scaler.pkl                  # Data scaler
├── preprocess_and_train.py     # Model training script
├── requirements.txt            # Python dependencies
├── migrate_database.py         # Database migration tool
└── diabetes_history.db         # SQLite database (auto-created)
```

### Documentation Files (Optional):
```
├── README.md                   # Project overview
├── DEPLOYMENT_GUIDE.md         # This file
├── START_HERE.md              # Quick start guide
├── QUICKSTART.md              # Setup instructions
├── PERFORMANCE_TIPS.md        # Optimization guide
├── IMPROVEMENTS.md            # Technical details
└── test_agents.py             # Testing script
```

---

## 🔧 Step-by-Step Installation

### Step 1: Install Python

#### Windows:
1. Download from https://www.python.org/downloads/
2. **Important**: Check "Add Python to PATH"
3. Install and verify:
   ```powershell
   python --version
   ```

#### macOS:
```bash
brew install python3
python3 --version
```

#### Linux:
```bash
sudo apt update
sudo apt install python3 python3-pip
python3 --version
```

### Step 2: Install Ollama

#### Windows:
1. Download from https://ollama.ai/
2. Run installer
3. Verify installation:
   ```powershell
   ollama --version
   ```

#### macOS:
```bash
brew install ollama
ollama --version
```

#### Linux:
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama --version
```

### Step 3: Transfer Project Files

#### Option A: Copy Entire Folder
Copy the `Smart diapredict` folder to your target system.

#### Option B: Create New Directory
```bash
# Create directory
mkdir -p ~/DIAPREDICT
cd ~/DIAPREDICT

# Copy files (use USB, cloud storage, etc.)
```

#### Option C: Git Clone (if in repository)
```bash
git clone <repository-url>
cd Smart\ diapredict
```

### Step 4: Install Python Dependencies

Navigate to project directory:
```bash
cd "path/to/Smart diapredict"
```

Install dependencies:
```bash
pip install -r requirements.txt
```

**If pip fails, try:**
```bash
# Windows
python -m pip install -r requirements.txt

# macOS/Linux
python3 -m pip install -r requirements.txt
```

### Step 5: Install Ollama Model

Open a terminal and run:
```bash
ollama pull llama3
```

Wait for download to complete.

Verify model:
```bash
ollama list
```

You should see `llama3(or your chosen llama3 variant, e.g. `llama3:8b`) in the list.

### Step 6: Verify Installation

Run the system check:
```bash
python check_ollama.py
```

**Expected output:**
```
✅ Ollama is running at http://localhost:11434
✅ llama3odel is available
✅ All systems ready!
```

---

## 🎯 Running the Application

### First Time Setup

#### 1. Start Ollama Server (Terminal 1)
```bash
ollama serve
```

**Keep this terminal open!**

#### 2. Check if Model Files Exist (Terminal 2)
```bash
# Check if model files exist
ls -la *.pkl

# If missing, train the model:
python preprocess_and_train.py
```

**Training takes 2-5 minutes and creates:**
- `scaler.pkl`
- `diabetes_xgb_model.pkl`

#### 3. Run Database Migration (First Time Only)
```bash
python migrate_database.py
```

#### 4. Start Streamlit App
```bash
streamlit run app.py
```

The app will open at http://localhost:8501

### Regular Usage (After First Setup)

Every time you want to use DIAPREDICT:

**Terminal 1:**
```bash
ollama serve
```

**Terminal 2:**
```bash
cd "path/to/Smart diapredict"
streamlit run app.py
```

---

## 📱 Using the Application

### 1. Input Data Tab
- Select gender
- Enter 7 health metrics (with normal ranges shown)
- Click "Analyze Health Data"

### 2. Prediction Results Tab
- View diabetes risk assessment
- See confidence score
- Review risk level

### 3. Agent Tabs (Interactive Chat)

#### Agent 1: Input Interpreter
**Ask questions like:**
- "Is my glucose level normal?"
- "What does my BMI indicate?"
- "Which values are concerning?"

#### Agent 2: Result Explainer
**Ask questions like:**
- "Why did I get this result?"
- "What factors contributed most?"
- "How accurate is this?"

#### Agent 3: Lifestyle Recommender
**Ask questions like:**
- "What foods should I eat?"
- "What exercise is best for me?"
- "How can I lower my risk?"

#### Agent 4: Report Generator
- Click "Generate Health Report"
- Download PDF report
- View comprehensive analysis

### 4. Historical Reports Tab
- View all past assessments
- Select report for details
- Track health trends

---

## 🔍 Troubleshooting

### Issue: "Ollama not found"
**Solution:**
```bash
# Check if Ollama is installed
ollama --version

# If not installed, reinstall Ollama
```

### Issue: "Model llama3ot found"
**Solution:**
```bash
# Pull the model
ollama pull llama3

# Verify
ollama list
```

### Issue: "Module not found" errors
**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Issue: "Port 8501 already in use"
**Solution:**
```bash
# Use different port
streamlit run app.py --server.port 8502
```

### Issue: "Model files not found"
**Solution:**
```bash
# Train the model
python preprocess_and_train.py
```

### Issue: Slow agent responses
**Solution:**
```bash
# Restart Ollama
# Close ollama serve terminal
# Wait 10 seconds
ollama serve
```

---

## 🌐 Network Configuration

### Running on Different IP/Port

#### Change Streamlit Port:
```bash
streamlit run app.py --server.port 8080
```

#### Access from Other Devices (Same Network):
```bash
# Find your IP address
# Windows: ipconfig
# macOS/Linux: ifconfig

# Run with network binding
streamlit run app.py --server.address 0.0.0.0

# Access from other device
# http://YOUR_IP_ADDRESS:8501
```

### Firewall Settings

**Windows:**
- Allow Python and Streamlit through Windows Firewall
- Allow Ollama on port 11434

**macOS/Linux:**
```bash
# Allow Streamlit
sudo ufw allow 8501/tcp

# Allow Ollama
sudo ufw allow 11434/tcp
```

---

## 💾 Data Backup

### Files to Backup:
1. **diabetes_history.db** - All prediction history
2. **diabetes.csv** - Original dataset
3. **diabetes_xgb_model.pkl** - Trained model
4. **scaler.pkl** - Data scaler

### Backup Command:
```bash
# Create backup directory
mkdir backup_$(date +%Y%m%d)

# Copy important files
cp diabetes_history.db diabetes.csv *.pkl backup_$(date +%Y%m%d)/
```

### Restore from Backup:
```bash
# Copy files back to project directory
cp backup_YYYYMMDD/* .
```

---

## 🔄 Updating the System

### Update Python Dependencies:
```bash
pip install -r requirements.txt --upgrade
```

### Update Ollama:
```bash
# Windows: Download new installer
# macOS: brew upgrade ollama
# Linux: curl -fsSL https://ollama.ai/install.sh | sh
```

### Update Ollama Model:
```bash
ollama pull llama3
```

---

## 📊 System Monitoring

### Check System Resources:
```bash
# Check Ollama status
curl http://localhost:11434/api/tags

# Check Python processes
ps aux | grep python

# Check disk space
df -h
```

### Performance Optimization:
- Close unnecessary applications
- Ensure 4GB+ RAM available
- Use SSD for faster model loading
- Keep Ollama running between requests

---

## 🔐 Security Considerations

### Production Deployment:
1. **Change default ports**
2. **Use HTTPS** (with reverse proxy)
3. **Add authentication** (Streamlit auth)
4. **Encrypt database** (if storing sensitive data)
5. **Regular backups**
6. **Keep dependencies updated**

### Not Recommended for:
- ❌ Production medical diagnosis
- ❌ Public internet (without security)
- ❌ HIPAA-compliant systems (as-is)

**This is an educational/research tool only.**

---

## 📦 Deployment Checklist

### Before Transferring to New System:

- [ ] Copy entire project folder
- [ ] Include all .pkl files
- [ ] Include diabetes.csv
- [ ] Include requirements.txt
- [ ] Copy diabetes_history.db (if preserving history)
- [ ] Document any custom settings

### On New System:

- [ ] Install Python 3.8+
- [ ] Install Ollama
- [ ] Pull llama3 model
- [ ] Install Python dependencies
- [ ] Run check_ollama.py
- [ ] Verify model files exist
- [ ] Test with streamlit run app.py

---

## 🆘 Getting Help

### Log Files Location:
- **Streamlit logs**: Check terminal output
- **Ollama logs**: Check terminal where `ollama serve` runs
- **Python errors**: Check terminal output

### Common Error Solutions:

| Error | Solution |
|-------|----------|
| Module not found | `pip install -r requirements.txt` |
| Ollama not running | `ollama serve` in separate terminal |
| Model not found | `ollama pull llama3` |
| Port in use | Use different port with `--server.port` |
| Database error | Run `python migrate_database.py` |

---

## 📈 Performance Benchmarks

### Expected Response Times:
- **Prediction**: < 1 second
- **Agent 1-3**: 10-20 seconds each
- **Agent 4 (Report)**: 25-40 seconds
- **PDF Generation**: 1-2 seconds

### System Load:
- **RAM Usage**: 2-3 GB (Ollama + Streamlit)
- **CPU Usage**: 50-80% during agent responses
- **Disk I/O**: Minimal

---

## ✅ Verification Tests

### After Installation:

1. **System Check:**
   ```bash
   python check_ollama.py
   ```

2. **Agent Speed Test:**
   ```bash
   python test_agents.py
   ```

3. **Application Test:**
   ```bash
   streamlit run app.py
   # Enter test data
   # Verify prediction works
   # Test each agent
   # Generate PDF report
   ```

---

## 🎓 Training New Model

If you want to retrain with different data:

1. **Replace diabetes.csv** with your dataset
   - Must have same columns
   - Must have 'Outcome' column (0/1)

2. **Run training:**
   ```bash
   python preprocess_and_train.py
   ```

3. **New files created:**
   - `diabetes_xgb_model.pkl`
   - `scaler.pkl`

4. **Restart Streamlit app**

---

## 📞 Support Information

### System Requirements Check:
```bash
python --version          # Should be 3.8+
ollama --version          # Should be installed
streamlit --version       # Should be installed
```

### Required Disk Space:
- Python packages: ~500 MB
- Ollama model: ~1.7 GB
- Application files: ~50 MB
- Database: ~10 MB (grows with usage)
- **Total**: ~2.5 GB minimum

---

## 🎉 Success Indicators

You know everything is working when:
- ✅ `check_ollama.py` passes all checks
- ✅ Streamlit app loads without errors
- ✅ Prediction completes in < 1 second
- ✅ Agents respond in 10-30 seconds
- ✅ PDF reports download successfully
- ✅ No timeout errors

---

## 📝 Version Information

**Current Version:** 1.0  
**Last Updated:** 2025-10-29  
**Python Version:** 3.8+  
**Ollama Model:** llama3
**Streamlit Version:** 1.27.0

---

**DIAPREDICT is now ready for deployment! 🎉**

For questions or issues, refer to the troubleshooting section above.
