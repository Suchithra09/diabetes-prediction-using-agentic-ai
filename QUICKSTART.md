# 🚀 DIAPREDICT Quick Start Guide

## Prerequisites Check

Before starting, make sure you have:
- ✅ Python 3.8 or higher installed
- ✅ Ollama installed from https://ollama.ai/
- ✅ diabetes.csv in the project folder

## Step-by-Step Setup (5 minutes)

### 1️⃣ Install Dependencies
Open PowerShell in the project directory and run:

```powershell
cd "C:\Users\USER\OneDrive\Desktop\Main project\Smart diapredict"
pip install -r requirements.txt
```

### 2️⃣ Start Ollama (In a separate terminal)
Open a **NEW** PowerShell window and run:

```powershell
ollama serve
```

Keep this terminal open! Ollama must be running for AI features to work.

### 3️⃣ Pull the AI Model (First time only)
In another terminal, run:

```powershell
ollama pull llama3
```

This downloads the AI model (~1.7 GB). Wait for it to complete.

### 4️⃣ Check System Status
Run the check script to verify everything is ready:

```powershell
python check_ollama.py
```

You should see:
```
✅ Ollama is running at http://localhost:11434
✅ llama3odel is available
✅ All systems ready!
```

### 5️⃣ Train the Model (First time only)
Generate the machine learning model files:

```powershell
python preprocess_and_train.py
```

This will:
- Process the diabetes dataset
- Optimize hyperparameters (50 trials)
- Train the XGBoost model
- Generate `scaler.pkl` and `diabetes_xgb_model.pkl`

Expected time: 2-5 minutes

### 6️⃣ Run the Application
Start the Streamlit web app:

```powershell
streamlit run app.py
```

The app will automatically open in your browser at http://localhost:8501

## 🎯 Using the Application

1. **Enter Health Metrics**: Use the tabs to input basic and advanced health information
2. **Click "Predict Diabetes Risk"**: Get instant ML-powered prediction
3. **Review AI Analysis**: Read personalized explanations and health recommendations
4. **Check History**: View past predictions in the sidebar

## ⚠️ Troubleshooting

### "Model llama3ot found" Error

**Solution:**
1. Make sure Ollama is running: `ollama serve` (in separate terminal)
2. Verify model is installed: `ollama list`
3. If not listed, pull it: `ollama pull llama3

### "Model files not found" Error

**Solution:**
Run the training script first: `python preprocess_and_train.py`

### Ollama Connection Timeout

**Solution:**
1. Check if Ollama is running: Open http://localhost:11434 in browser
2. Restart Ollama: Close the `ollama serve` terminal and start again
3. Check firewall isn't blocking port 11434

### AI Analysis Takes Too Long

**Tip:** The AI analysis typically takes 30-60 seconds. This is normal as the agents are analyzing your data and generating personalized recommendations.

## 🔄 Daily Usage

After initial setup, you only need to:

1. **Start Ollama** (in one terminal):
   ```powershell
   ollama serve
   ```

2. **Run the App** (in another terminal):
   ```powershell
   cd "C:\Users\USER\OneDrive\Desktop\Main project\Smart diapredict"
   streamlit run app.py
   ```

## 📊 Features Overview

### Machine Learning
- XGBoost classifier with 75-80% accuracy
- Optuna-optimized hyperparameters
- StandardScaler feature normalization

### AI Agents
- **Diabetes Risk Explainer**: Explains predictions in simple terms
- **Preventive Health Advisor**: Provides personalized recommendations

### Data Management
- SQLite database for prediction history
- Export history to CSV
- View past predictions with timestamps

### User Interface
- Modern, gradient-styled design
- Responsive tabs and columns
- Real-time BMI and risk indicators
- Animated prediction results
- Comprehensive error messages

## 🔐 Privacy

- All data stored locally (SQLite)
- No internet connection needed (except for initial model download)
- AI runs locally via Ollama
- No data sent to external servers

## 💡 Tips

1. **Accurate Results**: Enter actual health metrics for reliable predictions
2. **Save History**: All predictions are automatically saved for review
3. **Consult Professionals**: This tool is educational - always consult healthcare providers
4. **Update Model**: Retrain with `preprocess_and_train.py` if you update the dataset

## 📞 Need Help?

- Check the main README.md for detailed documentation
- Verify system status with `python check_ollama.py`
- Review error messages - they include troubleshooting steps

---

**Ready to start? Run `streamlit run app.py` and enjoy! 🎉**
