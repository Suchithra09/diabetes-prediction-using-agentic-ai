# 🚀 START HERE - Quick Launch Guide

## ✅ Pre-Flight Checklist

Run these steps **IN ORDER** every time you want to use DIAPREDICT:

### Step 1: Start Ollama (Terminal 1)
Open a **NEW** PowerShell terminal and keep it running:

```powershell
ollama serve
```

**Keep this terminal open!** You should see:
```
Ollama is running at http://localhost:11434
```

### Step 2: Verify Ollama (Terminal 2)
In your main terminal, verify the setup:

```powershell
cd "C:\Users\USER\OneDrive\Desktop\Main project\Smart diapredict"
python check_ollama.py
```

You should see:
```
✅ Ollama is running at http://localhost:11434
✅ llama3odel is available
```

### Step 3: Run DIAPREDICT
In the same terminal:

```powershell
streamlit run app.py
```

The app will open at http://localhost:8501

---

## 🐛 Error: "Model llama3ot found: 404"

**This means Ollama isn't running properly.**

### Solution:
1. **Close the Ollama terminal** (the one running `ollama serve`)
2. **Wait 5 seconds**
3. **Open a new terminal and run:**
   ```powershell
   ollama serve
   ```
4. **Wait for it to fully start** (you'll see "Ollama is running...")
5. **Then restart the Streamlit app**

### Alternative Solution:
If the above doesn't work:

```powershell
# Stop Ollama completely
taskkill /F /IM ollama.exe

# Wait 5 seconds, then start again
ollama serve
```

---

## 🐛 Error: "no such column: gender"

**This means the database wasn't migrated.**

### Solution:
```powershell
cd "C:\Users\USER\OneDrive\Desktop\Main project\Smart diapredict"
python migrate_database.py
```

You should see:
```
✅ Migration complete! Added 6 new columns.
```

---

## 🐛 Error: "pyarrow.lib.ArrowTypeError"

**This is a display issue with mixed data types in history.**

### Solution:
This error appears when viewing historical data but won't affect new predictions. You can:

1. **Ignore it** - New predictions will work fine
2. **Or clear old data:**
   ```powershell
   # Backup old database
   Copy-Item diabetes_history.db diabetes_history_backup.db
   
   # Delete old database
   Remove-Item diabetes_history.db
   
   # App will create fresh database on next run
   ```

---

## 📋 Complete Startup Sequence

### First Time Setup:
```powershell
# 1. Navigate to project
cd "C:\Users\USER\OneDrive\Desktop\Main project\Smart diapredict"

# 2. Migrate database (one time only)
python migrate_database.py

# 3. Open NEW terminal for Ollama
ollama serve

# 4. Back in main terminal, check system
python check_ollama.py

# 5. Run the app
streamlit run app.py
```

### Every Time After:
```powershell
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Run app
cd "C:\Users\USER\OneDrive\Desktop\Main project\Smart diapredict"
streamlit run app.py
```

---

## 🎯 Using the App

### Step-by-Step Workflow:

1. **📋 Input Data Tab**
   - Select gender
   - Enter 7 health metrics
   - Click "🔍 Analyze Health Data"

2. **🎯 Prediction Results Tab**
   - View your risk assessment
   - See confidence score

3. **🔍 Input Interpreter Tab**
   - Click "🚀 Run Input Interpreter"
   - Wait 20-40 seconds
   - Read health metrics interpretation

4. **📊 Result Explainer Tab**
   - Click "🚀 Run Result Explainer"
   - Wait 20-40 seconds
   - Read medical explanation

5. **🏃 Lifestyle Recommender Tab**
   - Click "🚀 Run Lifestyle Recommender"
   - Wait 20-40 seconds
   - Get personalized recommendations

6. **📄 Report Generator Tab**
   - Click "🚀 Generate Health Report"
   - Wait 30-50 seconds
   - Download PDF report

7. **📚 Historical Reports Tab**
   - View all past assessments
   - Select report for details

---

## ⚡ Quick Tips

- **Each agent takes 20-40 seconds** - Be patient!
- **Run agents in order** for best experience
- **Download PDFs** for your records
- **Keep Ollama terminal open** while using the app
- **Check system first** if you get errors

---

## 🆘 Still Having Issues?

1. **Restart everything:**
   ```powershell
   # Close all terminals
   # Wait 10 seconds
   # Start fresh with Step 1
   ```

2. **Verify Ollama model:**
   ```powershell
   ollama list
   ```
   You should see `llama3` in the list

3. **Re-pull model if needed:**
   ```powershell
   ollama pull llama3
   ```

4. **Check if something is using port 11434:**
   ```powershell
   netstat -ano | findstr :11434
   ```

---

## ✅ Success Indicators

You know everything is working when:

- ✅ Ollama terminal shows "running at http://localhost:11434"
- ✅ `check_ollama.py` passes all checks
- ✅ Streamlit app loads without errors
- ✅ You can make predictions
- ✅ Agents respond (takes 20-40 seconds each)
- ✅ PDFs download successfully

---

**Ready? Start with Step 1! 🚀**
