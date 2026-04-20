# 🩺 DIAPREDICT: Smart Diabetes Prediction

An AI-powered diabetes prediction system that combines machine learning with intelligent agents to provide accurate predictions, detailed explanations, and personalized health recommendations.

## 📋 Overview

DIAPREDICT is an end-to-end AI solution that:
- Predicts diabetes risk using an XGBoost model trained on the Pima Indians Diabetes Dataset
- Uses Optuna for hyperparameter optimization
- Employs AI agents (CrewAI + Ollama) to explain predictions and provide health recommendations
- Logs all predictions to a SQLite database for historical tracking
- Provides an intuitive Streamlit web interface

## 🛠️ Technology Stack

- **Python 3.8+**
- **Machine Learning**: XGBoost, scikit-learn
- **Hyperparameter Tuning**: Optuna
- **AI Agents**: CrewAI with Ollama (llama3
- **Web Framework**: Streamlit
- **Database**: SQLite
- **Data Processing**: pandas, numpy

## 📁 Project Structure

```
Smart diapredict/
├── diabetes.csv                    # Input dataset (Pima Indians Diabetes)
├── preprocess_and_train.py         # Data preprocessing and model training
├── agents.py                       # AI agent definitions (CrewAI)
├── app.py                          # Streamlit web application
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── scaler.pkl                      # Generated: Fitted StandardScaler
├── diabetes_xgb_model.pkl          # Generated: Trained XGBoost model
└── diabetes_history.db             # Generated: SQLite database
```

## 🚀 Installation

### Prerequisites

1. **Python 3.8 or higher**
2. **Ollama** installed and running locally
   - Install from: https://ollama.ai/
   - Pull the llama3odel: `ollama pull llllama3

### Setup Steps

1. **Clone or download this project** to your desired location

2. **Navigate to the project directory:**
   ```bash
   cd "C:\Users\USER\OneDrive\Desktop\Main project\Smart diapredict"
   ```

3. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # Activate on Windows
   venv\Scripts\activate
   
   # Activate on macOS/Linux
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Ensure you have the dataset:**
   - Place `diabetes.csv` in the project root directory
   - You can download it from: https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database

## 📊 Usage

### Step 1: Train the Model

Before running the web application, you need to train the model and generate the required artifacts:

```bash
python preprocess_and_train.py
```

This script will:
- Load and preprocess the diabetes.csv dataset
- Handle missing/invalid values
- Split data into training and testing sets
- Perform hyperparameter tuning with Optuna (50 trials)
- Train the final XGBoost model
- Evaluate the model on the test set
- Generate `scaler.pkl` and `diabetes_xgb_model.pkl`

**Expected Output:**
- Model accuracy metrics
- Confusion matrix
- Classification report
- Two pickle files: `scaler.pkl` and `diabetes_xgb_model.pkl`

### Step 2: Start Ollama (if not already running)

```bash
ollama serve
```

Ensure the llama3odel is available:
```bash
ollama pull llama3
```

### Step 3: Run the Streamlit Application

```bash
streamlit run app.py
```

The application will open in your default web browser (typically at http://localhost:8501)

## 💻 Using the Web Application

1. **Enter Patient Information:**
   - Pregnancies (0-20)
   - Glucose levels (mg/dL)
   - Blood Pressure (mm Hg)
   - Skin Thickness (mm)
   - Insulin levels (μU/mL)
   - BMI
   - Diabetes Pedigree Function (0-3)
   - Age (years)

2. **Click "Predict Diabetes Risk"**

3. **Review Results:**
   - Prediction result (has/does not have diabetes)
   - Confidence score
   - AI-generated explanation
   - Personalized health recommendations

4. **View History:**
   - Click "View Prediction History" in the sidebar to see past predictions

## 📊 Dataset Information

The **Pima Indians Diabetes Dataset** contains health metrics for 768 female patients:

- **Pregnancies**: Number of times pregnant
- **Glucose**: Plasma glucose concentration (2-hour oral glucose tolerance test)
- **BloodPressure**: Diastolic blood pressure (mm Hg)
- **SkinThickness**: Triceps skin fold thickness (mm)
- **Insulin**: 2-Hour serum insulin (μU/mL)
- **BMI**: Body mass index (weight in kg / height in m²)
- **DiabetesPedigreeFunction**: Diabetes pedigree function (genetic influence)
- **Age**: Age in years
- **Outcome**: Class variable (0 = no diabetes, 1 = has diabetes)

## 🤖 AI Agents

DIAPREDICT uses two specialized AI agents powered by CrewAI and Ollama:

### 1. Diabetes Risk Explainer
- **Role**: Explain prediction results in simple terms
- **Goal**: Help users understand their diabetes risk assessment
- **Output**: Clear, empathetic explanation of the prediction

### 2. Preventive Health Advisor
- **Role**: Recommend personalized lifestyle actions
- **Goal**: Provide practical advice for diabetes prevention/management
- **Output**: 3-5 actionable, personalized health recommendations

## 🔧 Configuration

### Ollama Settings

The default Ollama configuration in `agents.py`:
```python
llm = Ollama(
    model="llama3
    base_url="http://localhost:11434"
)
```

If your Ollama instance is running on a different port or host, modify these settings accordingly.

### Model Hyperparameters

The Optuna search space in `preprocess_and_train.py`:
- `n_estimators`: 100-1000
- `max_depth`: 3-10
- `learning_rate`: 0.01-0.3 (log scale)
- `subsample`: 0.5-1.0
- `colsample_bytree`: 0.5-1.0
- `gamma`: 0-5

To adjust the number of Optuna trials, modify line 141:
```python
study.optimize(..., n_trials=50)  # Change 50 to desired number
```

## 🗄️ Database Schema

Predictions are stored in `diabetes_history.db` with the following schema:

```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    pregnancies INTEGER,
    glucose REAL,
    blood_pressure REAL,
    skin_thickness REAL,
    insulin REAL,
    bmi REAL,
    diabetes_pedigree_function REAL,
    age INTEGER,
    prediction INTEGER,
    ai_analysis TEXT
);
```

## ⚠️ Troubleshooting

### Model files not found
**Error**: "Model files not found! Please run `preprocess_and_train.py` first"
- **Solution**: Run `python preprocess_and_train.py` to generate the model files

### Ollama connection error
**Error**: "Error running AI analysis"
- **Solution**: 
  1. Ensure Ollama is running: `ollama serve`
  2. Verify llama3s installed: `ollama pull llllama3
  3. Check that Ollama is accessible at http://localhost:11434

### Import errors
**Error**: "ModuleNotFoundError: No module named '...'"
- **Solution**: Ensure all dependencies are installed: `pip install -r requirements.txt`

### Dataset not found
**Error**: "FileNotFoundError: diabetes.csv"
- **Solution**: Ensure `diabetes.csv` is in the project root directory

## 📈 Model Performance

After training, the model typically achieves:
- **Accuracy**: ~75-80% on the test set
- **Precision/Recall**: Balanced for both classes
- Performance metrics are displayed after running `preprocess_and_train.py`

## 🔐 Privacy & Security

- All predictions are stored locally in SQLite
- No data is sent to external servers (except local Ollama)
- The application runs entirely on your local machine

## 📄 License

This project is for educational purposes only.

## ⚠️ Medical Disclaimer

**IMPORTANT**: This tool is designed for educational and research purposes only. It should NOT be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare professionals for medical decisions.

## 🤝 Contributing

This is an educational project. Feel free to modify and extend it for your learning purposes.
## 📸 Screenshots

### 🧾 Input Form
![Input](screenshots/input_data.png)

### 📊 Prediction Result
![Prediction](screenshots/predict_result.png)

### 🤖 Result Explanation
![Explanation](screenshots/result_explainer.png)

### 📈 Historical Report
![History](screenshots/historical_report.png)

### 📄 Report Generator
![Report](screenshots/report_generator.png)

## 📞 Support

For issues related to:
- **Ollama**: Visit https://ollama.ai/
- **Streamlit**: Visit https://docs.streamlit.io/
- **CrewAI**: Visit https://github.com/joaomdmoura/crewAI

## 🎓 Credits

- Dataset: UCI Machine Learning Repository (Pima Indians Diabetes Database)
- Machine Learning: XGBoost, scikit-learn
- AI Framework: CrewAI
- LLM: Ollama (llama3)

---

**Built with ❤️ using Python, XGBoost, CrewAI, and Streamlit**
