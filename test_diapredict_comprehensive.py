"""
DIAPREDICT: Comprehensive Test Suite
Tests for all components including the 4 AI agents, ML model, and database operations
"""

import unittest
import sqlite3
import os
import tempfile
import pickle
import numpy as np
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import requests
import json
import xgboost as xgb
from sklearn.preprocessing import StandardScaler

# Import project modules
import sys
sys.path.append('.')

try:
    from agents import (
        agent_system, 
        InputInterpreter, 
        ResultExplainer, 
        LifestyleRecommender, 
        ReportGenerator,
        call_ollama,
        test_ollama_connection
    )
    from app import (
        init_db,
        save_prediction_to_db,
        generate_pdf_report
    )
except ImportError as e:
    print(f"Import error: {e}")
    print("Please ensure you're running this from the project directory")


class TestOllamaConnection(unittest.TestCase):
    """Test Ollama API connection and response handling"""
    
    @patch('requests.post')
    def test_call_ollama_success(self, mock_post):
        """Test successful Ollama API call"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'response': 'Test AI response'}
        mock_post.return_value = mock_response
        
        result = call_ollama("Test prompt", "Test system", max_tokens=50)
        
        self.assertEqual(result, "Test AI response")
        mock_post.assert_called_once()
    
    @patch('requests.post')
    def test_call_ollama_404_error(self, mock_post):
        """Test 404 error (model not found)"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_post.return_value = mock_response
        
        result = call_ollama("Test prompt", "Test system")
        
        self.assertIn("LLM model 'llama3:8b-q4_0' not found", result)
        self.assertIn("ollama pull llama3:8b-q4_0", result)
    
    @patch('requests.post')
    def test_call_ollama_timeout(self, mock_post):
        """Test timeout handling"""
        mock_post.side_effect = requests.exceptions.Timeout()
        
        result = call_ollama("Test prompt", "Test system")
        
        self.assertIn("Response timeout from Ollama", result)
        self.assertIn("large model like llama3", result)
    
    @patch('requests.post')
    def test_call_ollama_connection_error(self, mock_post):
        """Test connection error handling"""
        mock_post.side_effect = requests.exceptions.ConnectionError()
        
        result = call_ollama("Test prompt", "Test system")
        
        self.assertIn("Cannot connect to Ollama", result)
        self.assertIn("ollama serve", result)
    
    @patch('requests.get')
    def test_ollama_connection_check(self, mock_get):
        """Test Ollama connection check function"""
        # Mock successful response with model
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'models': [{'name': 'llama3:8b-q4_0'}]
        }
        mock_get.return_value = mock_response
        
        success, message = test_ollama_connection()
        
        self.assertTrue(success)
        self.assertIn("llama3 found", message)


class TestInputInterpreter(unittest.TestCase):
    """Test Agent 1: Input Interpreter"""
    
    def setUp(self):
        self.interpreter = InputInterpreter()
        self.test_user_data = {
            'Age': 35,
            'Gender': 'Male',
            'BMI': 28.5,
            'Glucose': 140,
            'BloodPressure': 85
        }
    
    def test_interpreter_initialization(self):
        """Test interpreter initialization"""
        self.assertIsNotNone(self.interpreter.system)
        self.assertIn("Health Data Interpreter", self.interpreter.system)
        self.assertIn("health metrics", self.interpreter.system)
        self.assertEqual(len(self.interpreter.chat_history), 0)
    
    @patch('agents.call_ollama')
    def test_interpreter_chat_success(self, mock_ollama):
        """Test successful interpreter chat"""
        mock_ollama.return_value = "Your glucose level of 140 mg/dL is elevated..."
        
        result = self.interpreter.chat(
            "Is my glucose level normal?", 
            self.test_user_data
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()
        call_args = mock_ollama.call_args
        self.assertIn("glucose level normal", call_args[0][0])
        self.assertEqual(call_args[1]['max_tokens'], 120)
    
    @patch('agents.call_ollama')
    def test_interpreter_data_formatting(self, mock_ollama):
        """Test proper user data formatting in prompts"""
        mock_ollama.return_value = "Test response"
        
        self.interpreter.chat("Test question", self.test_user_data)
        
        call_args = mock_ollama.call_args[0][0]
        self.assertIn("Age 35", call_args)
        self.assertIn("Male", call_args)
        self.assertIn("BMI 28.5", call_args)
        self.assertIn("Glucose 140mg/dL", call_args)
    
    def test_interpreter_question_types(self):
        """Test different types of questions for interpreter"""
        valid_questions = [
            "Is my glucose level normal?",
            "What does Diabetes Pedigree Function mean?",
            "Which of my values are concerning?",
            "Are my blood pressure and BMI healthy?"
        ]
        
        with patch('agents.call_ollama') as mock_ollama:
            mock_ollama.return_value = "Test response"
            
            for question in valid_questions:
                result = self.interpreter.chat(question, self.test_user_data)
                self.assertIsNotNone(result)


class TestResultExplainer(unittest.TestCase):
    """Test Agent 2: Result Explainer"""
    
    def setUp(self):
        self.explainer = ResultExplainer()
        self.test_user_data = {
            'Age': 35,
            'Gender': 'Female',
            'BMI': 32.1,
            'Glucose': 155
        }
        self.prediction_result = "has diabetes"
        self.confidence = 78.5
    
    def test_explainer_initialization(self):
        """Test explainer initialization"""
        self.assertIsNotNone(self.explainer.system)
        self.assertIn("Medical AI Result Explainer", self.explainer.system)
        self.assertIn("machine learning predictions", self.explainer.system)
        self.assertEqual(len(self.explainer.chat_history), 0)
    
    @patch('agents.call_ollama')
    def test_explainer_chat_success(self, mock_ollama):
        """Test successful explainer chat"""
        mock_ollama.return_value = "The model predicted diabetes due to elevated glucose..."
        
        result = self.explainer.chat(
            "Why did I get this result?",
            self.test_user_data,
            self.prediction_result,
            self.confidence
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()
        call_args = mock_ollama.call_args
        self.assertIn("why did I get this result", call_args[0][0].lower())
    
    @patch('agents.call_ollama')
    def test_explainer_context_formatting(self, mock_ollama):
        """Test proper context formatting in explainer prompts"""
        mock_ollama.return_value = "Test response"
        
        self.explainer.chat(
            "Test question", 
            self.test_user_data, 
            self.prediction_result, 
            self.confidence
        )
        
        call_args = mock_ollama.call_args[0][0]
        self.assertIn("Result: has diabetes", call_args)
        self.assertIn("Confidence: 78.5%", call_args)
        self.assertIn("BMI 32.1", call_args)
        self.assertIn("Glucose 155mg/dL", call_args)
    
    def test_explainer_question_types(self):
        """Test different types of questions for explainer"""
        valid_questions = [
            "Why did I get this result?",
            "What factors contributed most to this prediction?",
            "What does 78% confidence mean?",
            "How reliable is this prediction?"
        ]
        
        with patch('agents.call_ollama') as mock_ollama:
            mock_ollama.return_value = "Test response"
            
            for question in valid_questions:
                result = self.explainer.chat(
                    question, 
                    self.test_user_data, 
                    self.prediction_result, 
                    self.confidence
                )
                self.assertIsNotNone(result)


class TestLifestyleRecommender(unittest.TestCase):
    """Test Agent 3: Lifestyle Recommender"""
    
    def setUp(self):
        self.recommender = LifestyleRecommender()
        self.test_user_data = {
            'Age': 45,
            'Gender': 'Male',
            'BMI': 29.8,
            'Glucose': 125
        }
        self.prediction_result = "does not have diabetes"
    
    def test_recommender_initialization(self):
        """Test recommender initialization"""
        self.assertIsNotNone(self.recommender.system)
        self.assertIn("Health & Lifestyle Coach", self.recommender.system)
        self.assertIn("diabetes prevention", self.recommender.system)
        self.assertEqual(len(self.recommender.chat_history), 0)
    
    @patch('agents.call_ollama')
    def test_recommender_chat_success(self, mock_ollama):
        """Test successful recommender chat"""
        mock_ollama.return_value = "1. Focus on cardio exercises...\n2. Reduce refined carbs..."
        
        result = self.recommender.chat(
            "What exercise should I do?",
            self.test_user_data,
            self.prediction_result
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()
        call_args = mock_ollama.call_args
        self.assertEqual(call_args[1]['max_tokens'], 160)
        self.assertEqual(call_args[1]['temperature'], 0.7)
    
    @patch('agents.call_ollama')
    def test_recommender_profile_formatting(self, mock_ollama):
        """Test proper profile formatting in recommender prompts"""
        mock_ollama.return_value = "Test response"
        
        self.recommender.chat(
            "Test question", 
            self.test_user_data, 
            self.prediction_result
        )
        
        call_args = mock_ollama.call_args[0][0]
        self.assertIn("Age 45", call_args)
        self.assertIn("BMI 29.8", call_args)
        self.assertIn("Glucose 125mg/dL", call_args)
        self.assertIn("Risk: does not have diabetes", call_args)
    
    def test_recommender_question_types(self):
        """Test different types of questions for recommender"""
        valid_questions = [
            "What kind of exercise do you recommend?",
            "What foods should I eat more often?",
            "Can you suggest 3 daily habits?",
            "How much weight should I lose?"
        ]
        
        with patch('agents.call_ollama') as mock_ollama:
            mock_ollama.return_value = "1. Exercise tip\n2. Diet tip\n3. Sleep tip"
            
            for question in valid_questions:
                result = self.recommender.chat(
                    question, 
                    self.test_user_data, 
                    self.prediction_result
                )
                self.assertIsNotNone(result)


class TestReportGenerator(unittest.TestCase):
    """Test Agent 4: Report Generator"""
    
    def setUp(self):
        self.report_generator = ReportGenerator()
        self.test_user_data = {
            'Age': 50,
            'Gender': 'Female',
            'BMI': 31.2,
            'Glucose': 145,
            'BloodPressure': 88
        }
        self.prediction_result = "has diabetes"
        self.confidence = 82.3
    
    def test_report_generator_initialization(self):
        """Test report generator initialization"""
        self.assertIsNotNone(self.report_generator.system)
        self.assertIn("medical documentation specialist", self.report_generator.system)
        self.assertIn("Executive Summary", self.report_generator.system)
    
    @patch('agents.call_ollama')
    def test_report_generation_success(self, mock_ollama):
        """Test successful report generation"""
        expected_report = """
        Executive Summary: 50-year-old female with elevated diabetes risk...
        Detailed Analysis: Key risk factors include BMI of 31.2...
        Top Recommendations: 1. Weight management 2. Glucose monitoring...
        Next Steps: Consult healthcare provider within 2 weeks...
        """
        mock_ollama.return_value = expected_report.strip()
        
        result = self.report_generator.generate(
            self.test_user_data,
            self.prediction_result,
            self.confidence
        )
        
        self.assertIsInstance(result, str)
        self.assertIn("Executive Summary", result)
        mock_ollama.assert_called_once()
        call_args = mock_ollama.call_args
        self.assertEqual(call_args[1]['max_tokens'], 260)
        self.assertEqual(call_args[1]['temperature'], 0.5)
    
    @patch('agents.call_ollama')
    def test_report_summary_formatting(self, mock_ollama):
        """Test proper summary formatting in report prompts"""
        mock_ollama.return_value = "Test report"
        
        self.report_generator.generate(
            self.test_user_data,
            self.prediction_result,
            self.confidence
        )
        
        call_args = mock_ollama.call_args[0][0]
        self.assertIn("Age 50", call_args)
        self.assertIn("Female", call_args)
        self.assertIn("BMI 31.2", call_args)
        self.assertIn("Glucose 145mg/dL", call_args)
        self.assertIn("Result: has diabetes (82.3%)", call_args)
    
    @patch('agents.call_ollama')
    def test_report_chat_functionality(self, mock_ollama):
        """Test report generator chat functionality"""
        mock_ollama.return_value = "The report indicates several risk factors..."
        
        result = self.report_generator.chat(
            "What are the key findings?",
            self.test_user_data,
            self.prediction_result,
            self.confidence
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()


class TestAgentSystem(unittest.TestCase):
    """Test the overall Agent System"""
    
    def setUp(self):
        self.test_user_data = {
            'Age': 40,
            'Gender': 'Male',
            'BMI': 27.5,
            'Glucose': 130,
            'BloodPressure': 82,
            'SkinThickness': 25,
            'Insulin': 90,
            'DiabetesPedigreeFunction': 0.8
        }
        self.prediction_result = "does not have diabetes"
        self.confidence = 68.2
    
    def test_agent_system_initialization(self):
        """Test that agent system initializes all agents"""
        self.assertIsInstance(agent_system.input_interpreter, InputInterpreter)
        self.assertIsInstance(agent_system.result_explainer, ResultExplainer)
        self.assertIsInstance(agent_system.lifestyle_recommender, LifestyleRecommender)
        self.assertIsInstance(agent_system.report_generator, ReportGenerator)
    
    @patch('agents.call_ollama')
    def test_chat_with_interpreter(self, mock_ollama):
        """Test agent system interpreter interface"""
        mock_ollama.return_value = "Your values look good overall..."
        
        result = agent_system.chat_with_interpreter(
            "Are my values normal?", 
            self.test_user_data
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()
    
    @patch('agents.call_ollama')
    def test_chat_with_explainer(self, mock_ollama):
        """Test agent system explainer interface"""
        mock_ollama.return_value = "The prediction is based on your glucose..."
        
        result = agent_system.chat_with_explainer(
            "Why this result?",
            self.test_user_data,
            self.prediction_result,
            self.confidence
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()
    
    @patch('agents.call_ollama')
    def test_chat_with_recommender(self, mock_ollama):
        """Test agent system recommender interface"""
        mock_ollama.return_value = "Try 30 minutes of walking daily..."
        
        result = agent_system.chat_with_recommender(
            "What exercise should I do?",
            self.test_user_data,
            self.prediction_result
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()
    
    @patch('agents.call_ollama')
    def test_generate_report(self, mock_ollama):
        """Test agent system report generation"""
        mock_ollama.return_value = "Executive Summary: Patient shows low risk..."
        
        result = agent_system.generate_report(
            self.test_user_data,
            self.prediction_result,
            self.confidence
        )
        
        self.assertIsInstance(result, str)
        mock_ollama.assert_called_once()


class TestDatabaseOperations(unittest.TestCase):
    """Test database operations"""
    
    def setUp(self):
        """Create temporary database for testing"""
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db_path = self.temp_db.name
        self.temp_db.close()
        
        # Patch the database path
        self.db_patcher = patch('app.sqlite3.connect')
        self.mock_connect = self.db_patcher.start()
        
        self.test_user_inputs = {
            'Gender': 'Male',
            'Glucose': 130,
            'BloodPressure': 80,
            'SkinThickness': 25,
            'Insulin': 85,
            'BMI': 26.5,
            'DiabetesPedigreeFunction': 0.5,
            'Age': 35
        }
        
        self.test_agent_outputs = {
            'interpretation': 'Your glucose is slightly elevated...',
            'explanation': 'The model detected risk factors...',
            'recommendations': 'Try regular exercise...',
            'report': 'Executive Summary: Low risk patient...'
        }
    
    def tearDown(self):
        """Clean up temporary database"""
        self.db_patcher.stop()
        if os.path.exists(self.temp_db_path):
            os.unlink(self.temp_db_path)
    
    def test_init_db(self):
        """Test database initialization"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        self.mock_connect.return_value = mock_conn
        
        init_db()
        
        self.mock_connect.assert_called_once()
        mock_cursor.execute.assert_called_once()
        mock_conn.commit.assert_called_once()
        mock_conn.close.assert_called_once()
    
    def test_save_prediction_to_db_success(self):
        """Test successful prediction save"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        self.mock_connect.return_value = mock_conn
        
        result = save_prediction_to_db(
            self.test_user_inputs,
            1,  # prediction
            75.5,  # confidence
            self.test_agent_outputs
        )
        
        self.assertTrue(result)
        self.mock_connect.assert_called_once()
        mock_cursor.execute.assert_called_once()
        mock_conn.commit.assert_called_once()
        mock_conn.close.assert_called_once()
    
    def test_save_prediction_to_db_error(self):
        """Test database save error handling"""
        self.mock_connect.side_effect = Exception("Database error")
        
        with patch('app.st.error') as mock_st_error:
            result = save_prediction_to_db(
                self.test_user_inputs,
                0,
                65.2,
                self.test_agent_outputs
            )
            
            self.assertFalse(result)
            mock_st_error.assert_called_once()


class TestPDFGeneration(unittest.TestCase):
    """Test PDF report generation"""
    
    def setUp(self):
        self.test_user_data = {
            'Gender': 'Female',
            'Age': 42,
            'BMI': 28.3,
            'Glucose': 135
        }
        self.prediction_text = "does not have diabetes"
        self.confidence = 72.1
        self.agent_outputs = {
            'interpretation': 'Your health metrics show...',
            'explanation': 'The AI model determined...',
            'recommendations': 'Focus on diet and exercise...',
            'report': 'Comprehensive health assessment...'
        }
    
    @patch('app.SimpleDocTemplate')
    @patch('app.getSampleStyleSheet')
    def test_generate_pdf_report_success(self, mock_styles, mock_doc):
        """Test successful PDF generation"""
        mock_buffer = Mock()
        mock_doc_instance = Mock()
        mock_doc.return_value = mock_doc_instance
        mock_styles.return_value = {'Heading1': Mock(), 'Heading2': Mock(), 'Normal': Mock()}
        
        with patch('app.io.BytesIO', return_value=mock_buffer):
            result = generate_pdf_report(
                self.test_user_data,
                self.prediction_text,
                self.confidence,
                self.agent_outputs
            )
            
            self.assertEqual(result, mock_buffer)
            mock_doc_instance.build.assert_called_once()
            mock_buffer.seek.assert_called_once_with(0)


class TestMLModelIntegration(unittest.TestCase):
    """Test ML model integration (mocked)"""
    
    def setUp(self):
        """Set up mock model and scaler"""
        self.mock_model = Mock()
        self.mock_scaler = Mock()
        
        # Mock prediction outputs
        self.mock_model.predict.return_value = np.array([1])  # Has diabetes
        self.mock_model.predict_proba.return_value = np.array([[0.25, 0.75]])  # 75% confidence
        
        # Mock scaler transform
        self.mock_scaler.transform.return_value = np.array([[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]])
    
    def test_model_prediction_flow(self):
        """Test complete ML prediction flow"""
        # Test input data
        input_data = np.array([[0, 150, 90, 30, 120, 32.0, 0.8, 45]])
        
        # Transform input
        scaled_input = self.mock_scaler.transform(input_data)
        
        # Make prediction
        prediction = self.mock_model.predict(scaled_input)[0]
        prediction_proba = self.mock_model.predict_proba(scaled_input)[0]
        confidence = prediction_proba[prediction] * 100
        
        # Assertions
        self.assertEqual(prediction, 1)
        self.assertEqual(confidence, 75.0)
        self.mock_scaler.transform.assert_called_once()
        self.mock_model.predict.assert_called_once()
        self.mock_model.predict_proba.assert_called_once()
    
    def test_prediction_text_generation(self):
        """Test prediction text generation"""
        prediction = 1
        prediction_text = "has diabetes" if prediction == 1 else "does not have diabetes"
        self.assertEqual(prediction_text, "has diabetes")
        
        prediction = 0
        prediction_text = "has diabetes" if prediction == 1 else "does not have diabetes"
        self.assertEqual(prediction_text, "does not have diabetes")


class TestErrorHandling(unittest.TestCase):
    """Test error handling across the system"""
    
    @patch('agents.call_ollama')
    def test_agent_error_handling(self, mock_ollama):
        """Test agent error handling"""
        # Test various error scenarios
        mock_ollama.return_value = "❌ Cannot connect to Ollama"
        
        result = agent_system.chat_with_interpreter("Test", {'Age': 30, 'Gender': 'Male'})
        self.assertIn("Cannot connect to Ollama", result)
    
    def test_invalid_user_data_handling(self):
        """Test handling of invalid user data"""
        invalid_data = {}  # Missing required fields
        
        with patch('agents.call_ollama') as mock_ollama:
            mock_ollama.return_value = "Error: Missing data"
            
            # Should not crash, should handle gracefully
            result = agent_system.chat_with_interpreter("Test question", invalid_data)
            self.assertIsInstance(result, str)


class TestPerformanceAndLimits(unittest.TestCase):
    """Test performance characteristics and limits"""
    
    def test_agent_token_limits(self):
        """Test that agents use appropriate token limits"""
        # Check that agents are configured with reasonable token limits
        with patch('agents.call_ollama') as mock_ollama:
            mock_ollama.return_value = "Test response"
            
            # Test each agent's token limits
            agent_system.chat_with_interpreter("Test", {'Age': 30})
            self.assertEqual(mock_ollama.call_args[1]['max_tokens'], 120)
            
            agent_system.chat_with_explainer("Test", {'Age': 30}, "result", 75.0)
            self.assertEqual(mock_ollama.call_args[1]['max_tokens'], 120)
            
            agent_system.chat_with_recommender("Test", {'Age': 30}, "result")
            self.assertEqual(mock_ollama.call_args[1]['max_tokens'], 160)
            
            agent_system.generate_report({'Age': 30}, "result", 75.0)
            self.assertEqual(mock_ollama.call_args[1]['max_tokens'], 260)
    
    def test_long_input_handling(self):
        """Test handling of very long inputs"""
        long_question = "What should I do? " * 100  # Very long question
        
        with patch('agents.call_ollama') as mock_ollama:
            mock_ollama.return_value = "I can help with that..."
            
            result = agent_system.chat_with_interpreter(
                long_question, 
                {'Age': 30, 'Gender': 'Male', 'BMI': 25}
            )
            
            self.assertIsInstance(result, str)
            # Should still make the call despite long input
            mock_ollama.assert_called_once()


def run_all_tests():
    """Run all test suites"""
    
    # Create test suite
    test_classes = [
        TestOllamaConnection,
        TestInputInterpreter,
        TestResultExplainer,
        TestLifestyleRecommender,
        TestReportGenerator,
        TestAgentSystem,
        TestDatabaseOperations,
        TestPDFGeneration,
        TestMLModelIntegration,
        TestErrorHandling,
        TestPerformanceAndLimits
    ]
    
    suite = unittest.TestSuite()
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print(f"\n{'='*70}")
    print(f"TEST SUMMARY")
    print(f"{'='*70}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print(f"\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print(f"\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback.split('Exception:')[-1].strip()}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("DIAPREDICT Comprehensive Test Suite")
    print("="*70)
    
    success = run_all_tests()
    
    if success:
        print(f"\n🎉 All tests passed successfully!")
        exit(0)
    else:
        print(f"\n❌ Some tests failed. Please review the output above.")
        exit(1)