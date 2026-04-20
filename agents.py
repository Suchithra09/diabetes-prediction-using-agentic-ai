"""
DIAPREDICT: AI Agent System with Direct Ollama Integration
4 specialized chatbot-style agents that can answer questions
"""

import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"

def call_ollama(prompt, system_message, max_tokens=200, temperature=0.6):
    """Direct call to Ollama API with speed-optimized settings"""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                # Use a smaller, quantized llama3 variant for faster responses.
                # Make sure to pull it first: `ollama pull llama3`
                "model": "llama3",
                "prompt": f"{system_message}\n\n{prompt}",
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,  # Max tokens per reply
                    "top_k": 20,  # Reduced for faster sampling
                    "top_p": 0.85,
                    "num_ctx": 512,  # Smaller context for speed
                    "num_thread": 4,  # Balanced threading
                    "repeat_penalty": 1.15,  # Avoid repetition
                    "num_batch": 8,  # Batch processing
                    "num_gpu": 1  # GPU acceleration if available
                }
            },
            timeout=120  # Allow up to 2 minutes for model load/response
        )

        if response.status_code == 200:
            result = response.json().get('response', '')
            return str(result).strip()
        elif response.status_code == 404:
            # Common case: model name not found in Ollama
            return ("❌ LLM model 'llama3' not found in Ollama. "
                    "Run 'ollama pull llama3' (or adjust the model name in agents.py "
                    "to match the installed model shown by 'ollama list').")
        else:
            return f"Error: Unable to get response (Status: {response.status_code})"
    except requests.exceptions.Timeout:
        return ("⚠️ Response timeout from Ollama. This often happens the first time a large "
                "model like llama3 is loaded. Please check that `ollama serve` is running, "
                "the `llama3` model is installed, and try again.")
    except requests.exceptions.ConnectionError:
        return "❌ Cannot connect to Ollama. Please run 'ollama serve' in a terminal first."
    except Exception as e:
        return f"Error: {str(e)}"

# Agent 1: Input Interpreter (Interactive)
class InputInterpreter:
    """Interactive chatbot for health data interpretation"""
    
    def __init__(self):
        self.system = """You are an expert Health Data Interpreter AI assistant. You specialize in analyzing patient health metrics like glucose levels, BMI, blood pressure, insulin, age, and other diabetes-related measurements.

Your role:
- Explain what health metrics mean and whether they're within normal ranges
- Analyze how different metrics relate to diabetes risk
- Provide clear, easy-to-understand explanations about medical measurements
- Compare patient values to standard medical guidelines

Communication style:
- Be conversational, friendly, and professional
- Use clear language without excessive medical jargon
- Provide specific numbers and comparisons when relevant
- Be encouraging and supportive
- Answer directly and comprehensively

Scope: Focus ONLY on health data interpretation. For prediction explanations or lifestyle advice, redirect to other specialists."""
        self.chat_history = []
    
    def chat(self, question, user_data):
        """Interactive chat about health data"""
        data_str = f"Age {user_data.get('Age')}, {user_data.get('Gender')}, BMI {user_data.get('BMI')}, Glucose {user_data.get('Glucose')}mg/dL, BP {user_data.get('BloodPressure')}mmHg"
        
        prompt = f"Patient: {data_str}\nQ: {question}\nA (be specific and helpful):"
        
        # Shorter max_tokens for faster responses
        return call_ollama(prompt, self.system, max_tokens=120, temperature=0.6)

# Agent 2: Result Explainer (Interactive)
class ResultExplainer:
    """Interactive chatbot explaining ML predictions"""
    
    def __init__(self):
        self.system = """You are an expert Medical AI Result Explainer. You specialize in explaining machine learning predictions for diabetes risk assessment.

Your expertise:
- Explain why the AI model made specific predictions
- Describe which factors contributed most to the result
- Clarify model confidence levels and what they mean
- Discuss risk factors and their medical significance
- Explain the relationship between different health metrics and diabetes risk

Communication style:
- Be clear, thorough, and evidence-based
- Explain complex concepts in understandable terms
- Use analogies when helpful
- Provide context and comparisons
- Be reassuring but honest about risks
- Answer questions completely without being overly brief

Scope: Focus on prediction results, model accuracy, and risk factor analysis. For raw data questions or lifestyle advice, direct users to appropriate specialists."""
        self.chat_history = []
    
    def chat(self, question, user_data, prediction_result, confidence):
        """Interactive chat about prediction"""
        context = f"Result: {prediction_result}, Confidence: {confidence:.1f}%, BMI {user_data.get('BMI')}, Glucose {user_data.get('Glucose')}mg/dL"
        
        prompt = f"{context}\nQ: {question}\nA (explain clearly):"
        
        # Shorter max_tokens for faster responses
        return call_ollama(prompt, self.system, max_tokens=120, temperature=0.6)

# Agent 3: Lifestyle Recommender (Interactive)
class LifestyleRecommender:
    """Interactive chatbot for lifestyle and health advice"""
    
    def __init__(self):
        self.system = """You are an expert Health & Lifestyle Coach specializing in diabetes prevention and management. You provide personalized, actionable advice on diet, exercise, stress management, and healthy habits.

Your expertise:
- Nutrition guidance for blood sugar management
- Exercise recommendations tailored to fitness levels
- Sleep, stress, and lifestyle optimization
- Practical daily habits for diabetes prevention
- Specific food choices and meal planning
- Realistic, sustainable lifestyle changes

Communication style:
- Be motivating, supportive, and encouraging
- Provide specific, actionable recommendations
- Include practical examples and tips
- Personalize advice based on patient profile
- Be realistic and avoid overwhelming users
- Offer step-by-step guidance when helpful
- Use positive reinforcement

Scope: Focus on lifestyle, diet, exercise, and prevention. For medical questions or prediction explanations, redirect appropriately."""
        self.chat_history = []
    
    def chat(self, question, user_data, prediction_result):
        """Interactive chat for lifestyle advice"""
        profile = f"Age {user_data.get('Age')}, BMI {user_data.get('BMI')}, Glucose {user_data.get('Glucose')}mg/dL, Risk: {prediction_result}"
        
        prompt = f"{profile}\nQ: {question}\nA (give 3-4 specific tips):"
        
        # Slightly shorter max_tokens for faster responses
        return call_ollama(prompt, self.system, max_tokens=160, temperature=0.7)

# Agent 4: Report Generator
class ReportGenerator:
    """Creates comprehensive health reports"""
    
    def __init__(self):
        self.system = """You are a medical documentation specialist creating comprehensive health assessment reports. Your reports should be professional, thorough, and easy to understand.

Report structure:
1. Executive Summary (patient overview and key finding)
2. Detailed Analysis (risk factors, concerning metrics)
3. Top Recommendations (3-5 specific, actionable steps)
4. Next Steps (follow-up actions and timeline)

Style: Professional, clear, supportive tone with specific details and actionable guidance."""
    
    def generate(self, user_data, prediction_result, confidence):
        """Generate comprehensive report"""
        summary = f"Age {user_data.get('Age')}, {user_data.get('Gender')}, BMI {user_data.get('BMI')}, Glucose {user_data.get('Glucose')}mg/dL, BP {user_data.get('BloodPressure')}mmHg"
        
        prompt = f"{summary}\nResult: {prediction_result} ({confidence:.1f}%)\n\nCreate report with: 1) Summary 2) Analysis 3) Top 3 recommendations 4) Next steps:"
        
        # Slightly shorter for speed, but still long-form
        return call_ollama(prompt, self.system, max_tokens=260, temperature=0.5)
    
    def chat(self, question, user_data, prediction_result, confidence):
        """Answer questions about the report"""
        prompt = f"""Report Context:
Patient Data: {json.dumps(user_data, indent=2)}
Assessment: {prediction_result} (Confidence: {confidence:.1f}%)

Question: {question}

Answer as a medical documentation specialist explaining the report contents."""
        
        return call_ollama(prompt, self.system)

# Agent System Wrapper
class DiabetesAgentSystem:
    """Interactive chatbot system for diabetes health support"""
    
    def __init__(self):
        self.input_interpreter = InputInterpreter()
        self.result_explainer = ResultExplainer()
        self.lifestyle_recommender = LifestyleRecommender()
        self.report_generator = ReportGenerator()
    
    # Interactive chat methods (Agents 1-3 are pure chatbots)
    def chat_with_interpreter(self, question, user_data):
        """Chat with Input Interpreter about health data"""
        return self.input_interpreter.chat(question, user_data)
    
    def chat_with_explainer(self, question, user_data, prediction_result, confidence):
        """Chat with Result Explainer about predictions"""
        return self.result_explainer.chat(question, user_data, prediction_result, confidence)
    
    def chat_with_recommender(self, question, user_data, prediction_result):
        """Chat with Lifestyle Recommender about health habits"""
        return self.lifestyle_recommender.chat(question, user_data, prediction_result)
    
    # Report Generator only (generates full report, not interactive)
    def generate_report(self, user_data, prediction_result, confidence):
        """Generate comprehensive health report (not interactive)"""
        return self.report_generator.generate(user_data, prediction_result, confidence)

# Create singleton instance
agent_system = DiabetesAgentSystem()

# Test function
def test_ollama_connection():
    """Test if Ollama is accessible and llama3 is available"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            llama_found = any('llama3' in m.get('name', '') for m in models)
            return llama_found, ("Ollama connected and llama3 found" if llama_found
                                 else "llama3 not found (run 'ollama pull llama3')")
        return False, "Ollama not responding"
    except Exception:
        return False, "Cannot connect to Ollama"

if __name__ == "__main__":
    # Test connection
    success, message = test_ollama_connection()
    print(f"Connection test: {'✅' if success else '❌'} {message}")
