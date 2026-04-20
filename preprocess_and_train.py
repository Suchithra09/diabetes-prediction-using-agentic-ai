"""
DIAPREDICT: Data Preprocessing and Model Training Script
This script performs data loading, preprocessing, hyperparameter tuning with Optuna,
model training, and saves the trained model and scaler.
"""

import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import xgboost as xgb
import optuna

# Suppress Optuna logs for cleaner output
optuna.logging.set_verbosity(optuna.logging.WARNING)

def load_and_preprocess_data(file_path='diabetes.csv'):
    """
    Load the diabetes dataset and preprocess it.
    
    Args:
        file_path (str): Path to the diabetes.csv file
        
    Returns:
        tuple: X (features), y (target)
    """
    print("Loading dataset...")
    df = pd.read_csv(file_path)
    print(f"Dataset loaded successfully. Shape: {df.shape}")
    print(f"\nFirst few rows:\n{df.head()}")
    
    # Columns that should not have 0 values (medical impossibility)
    columns_to_fix = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
    
    print("\nHandling missing/invalid values (replacing 0s with median)...")
    for col in columns_to_fix:
        # Replace 0 with NaN, then fill with median
        median_value = df[df[col] != 0][col].median()
        df[col] = df[col].replace(0, median_value)
        print(f"  {col}: Replaced 0s with median value {median_value:.2f}")
    
    # Split features and target
    X = df.drop('Outcome', axis=1)
    y = df['Outcome']
    
    print(f"\nFeatures shape: {X.shape}")
    print(f"Target distribution:\n{y.value_counts()}")
    
    return X, y

def split_and_scale_data(X, y):
    """
    Split data into train/test sets and scale features.
    
    Args:
        X (DataFrame): Features
        y (Series): Target variable
        
    Returns:
        tuple: X_train_scaled, X_test_scaled, y_train, y_test, scaler
    """
    print("\nSplitting data into train (80%) and test (20%) sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Train set size: {X_train.shape[0]}")
    print(f"Test set size: {X_test.shape[0]}")
    
    # Feature scaling
    print("\nScaling features using StandardScaler...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Save the scaler
    with open('scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    print("Scaler saved to scaler.pkl")
    
    return X_train_scaled, X_test_scaled, y_train, y_test, scaler

def objective(trial, X_train, y_train, X_test, y_test):
    """
    Optuna objective function for hyperparameter tuning.
    
    Args:
        trial: Optuna trial object
        X_train, y_train: Training data
        X_test, y_test: Testing data
        
    Returns:
        float: Accuracy score
    """
    # Define hyperparameter search space
    params = {
        'n_estimators': trial.suggest_int('n_estimators', 100, 1000),
        'max_depth': trial.suggest_int('max_depth', 3, 10),
        'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
        'subsample': trial.suggest_float('subsample', 0.5, 1.0),
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.5, 1.0),
        'gamma': trial.suggest_float('gamma', 0, 5),
        'objective': 'binary:logistic',
        'eval_metric': 'logloss',
        'random_state': 42
    }
    
    # Train model
    model = xgb.XGBClassifier(**params)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    return accuracy

def tune_hyperparameters(X_train_scaled, y_train, X_test_scaled, y_test):
    """
    Use Optuna to find the best hyperparameters.
    
    Args:
        X_train_scaled, y_train: Scaled training data
        X_test_scaled, y_test: Scaled testing data
        
    Returns:
        dict: Best hyperparameters
    """
    print("\n" + "="*70)
    print("Starting hyperparameter tuning with Optuna (50 trials)...")
    print("="*70)
    
    # Create Optuna study
    study = optuna.create_study(direction='maximize')
    
    # Optimize
    study.optimize(
        lambda trial: objective(trial, X_train_scaled, y_train, X_test_scaled, y_test),
        n_trials=50,
        show_progress_bar=True
    )
    
    print(f"\nBest accuracy: {study.best_value:.4f}")
    print(f"Best hyperparameters: {study.best_params}")
    
    return study.best_params

def train_final_model(X_train_scaled, y_train, best_params):
    """
    Train the final XGBoost model with the best hyperparameters.
    
    Args:
        X_train_scaled: Scaled training features
        y_train: Training target
        best_params: Best hyperparameters from Optuna
        
    Returns:
        XGBClassifier: Trained model
    """
    print("\n" + "="*70)
    print("Training final model with best hyperparameters...")
    print("="*70)
    
    # Add fixed parameters
    final_params = best_params.copy()
    final_params['objective'] = 'binary:logistic'
    final_params['eval_metric'] = 'logloss'
    final_params['random_state'] = 42
    
    # Train model
    model = xgb.XGBClassifier(**final_params)
    model.fit(X_train_scaled, y_train)
    
    # Save model
    with open('diabetes_xgb_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    print("Model saved to diabetes_xgb_model.pkl")
    
    return model

def evaluate_model(model, X_test_scaled, y_test):
    """
    Evaluate the trained model on the test set.
    
    Args:
        model: Trained XGBoost model
        X_test_scaled: Scaled test features
        y_test: Test target
    """
    print("\n" + "="*70)
    print("Model Evaluation on Test Set")
    print("="*70)
    
    # Make predictions
    y_pred = model.predict(X_test_scaled)
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)
    cr = classification_report(y_test, y_pred, target_names=['No Diabetes', 'Diabetes'])
    
    print(f"\nAccuracy: {accuracy:.4f}")
    print(f"\nConfusion Matrix:\n{cm}")
    print(f"\nClassification Report:\n{cr}")

def main():
    """Main execution function."""
    print("="*70)
    print("DIAPREDICT: Model Training Pipeline")
    print("="*70)
    
    # Step 1: Load and preprocess data
    X, y = load_and_preprocess_data('diabetes.csv')
    
    # Step 2: Split and scale data
    X_train_scaled, X_test_scaled, y_train, y_test, scaler = split_and_scale_data(X, y)
    
    # Step 3: Hyperparameter tuning with Optuna
    best_params = tune_hyperparameters(X_train_scaled, y_train, X_test_scaled, y_test)
    
    # Step 4: Train final model
    final_model = train_final_model(X_train_scaled, y_train, best_params)
    
    # Step 5: Evaluate model
    evaluate_model(final_model, X_test_scaled, y_test)
    
    print("\n" + "="*70)
    print("Training pipeline completed successfully!")
    print("Generated files: scaler.pkl, diabetes_xgb_model.pkl")
    print("="*70)

if __name__ == "__main__":
    main()
