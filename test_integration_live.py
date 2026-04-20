"""
DIAPREDICT: Integration Tests with Live Ollama
Manual test scenarios for end-to-end testing with actual AI responses
"""

import time
import json
from datetime import datetime

# Import project modules
try:
    from agents import agent_system, test_ollama_connection
    from app import init_db, save_prediction_to_db, generate_pdf_report
except ImportError as e:
    print(f"Import error: {e}")
    print("Please ensure you're running this from the project directory")
    exit(1)


class LiveTestScenarios:
    """Live integration tests with actual Ollama responses"""
    
    def __init__(self):
        self.test_cases = [
            {
                'name': 'High Risk Patient',
                'user_data': {
                    'Age': 55,
                    'Gender': 'Female',
                    'BMI': 34.2,
                    'Glucose': 180,
                    'BloodPressure': 95,
                    'SkinThickness': 35,
                    'Insulin': 200,
                    'DiabetesPedigreeFunction': 1.2
                },
                'prediction': 'has diabetes',
                'confidence': 85.7,
                'test_questions': {
                    'interpreter': [
                        "Is my glucose level of 180 mg/dL normal?",
                        "What does my BMI of 34.2 indicate?",
                        "Which of my values are most concerning?"
                    ],
                    'explainer': [
                        "Why did I get a positive diabetes prediction?",
                        "What factors contributed most to this high-risk result?",
                        "What does 85.7% confidence mean for my case?"
                    ],
                    'recommender': [
                        "What foods should I avoid to manage my diabetes risk?",
                        "What type of exercise is safe for someone with my profile?",
                        "Can you give me 3 daily habits to improve my health?"
                    ]
                }
            },
            {
                'name': 'Low Risk Patient',
                'user_data': {
                    'Age': 28,
                    'Gender': 'Male',
                    'BMI': 22.5,
                    'Glucose': 85,
                    'BloodPressure': 65,
                    'SkinThickness': 15,
                    'Insulin': 70,
                    'DiabetesPedigreeFunction': 0.3
                },
                'prediction': 'does not have diabetes',
                'confidence': 78.2,
                'test_questions': {
                    'interpreter': [
                        "Are all my health metrics in normal ranges?",
                        "Is my glucose level of 85 mg/dL healthy?",
                        "What does my low BMI indicate about my health?"
                    ],
                    'explainer': [
                        "Why did I get a negative diabetes prediction?",
                        "What protective factors do I have against diabetes?",
                        "How reliable is this prediction for someone young like me?"
                    ],
                    'recommender': [
                        "How can I maintain my current healthy status?",
                        "What preventive measures should I take for the future?",
                        "Are there any lifestyle improvements I could make?"
                    ]
                }
            },
            {
                'name': 'Borderline Risk Patient',
                'user_data': {
                    'Age': 42,
                    'Gender': 'Male',
                    'BMI': 27.8,
                    'Glucose': 125,
                    'BloodPressure': 82,
                    'SkinThickness': 25,
                    'Insulin': 110,
                    'DiabetesPedigreeFunction': 0.6
                },
                'prediction': 'does not have diabetes',
                'confidence': 62.1,
                'test_questions': {
                    'interpreter': [
                        "Is my glucose level of 125 mg/dL in the prediabetic range?",
                        "Am I considered overweight with a BMI of 27.8?",
                        "Which values put me at borderline risk?"
                    ],
                    'explainer': [
                        "Why is my confidence score relatively low at 62%?",
                        "What does borderline risk mean for my future health?",
                        "Should I be concerned about developing diabetes later?"
                    ],
                    'recommender': [
                        "What steps can I take to lower my prediabetes risk?",
                        "How much weight should I lose to reach a healthier BMI?",
                        "What dietary changes would be most effective for me?"
                    ]
                }
            }
        ]
        
        self.results = {
            'system_check': None,
            'test_cases': [],
            'performance_metrics': {},
            'errors': []
        }
    
    def check_system_readiness(self):
        """Check if Ollama and models are ready"""
        print("🔍 Checking system readiness...")
        
        success, message = test_ollama_connection()
        self.results['system_check'] = {
            'success': success,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }
        
        if success:
            print(f"✅ {message}")
            return True
        else:
            print(f"❌ {message}")
            print("\n🛠️ Please ensure:")
            print("1. Ollama is running: ollama serve")
            print("2. Model is installed: ollama pull llama3:8b-q4_0")
            return False
    
    def test_agent_performance(self, agent_name, agent_func, questions, test_case_name, *args):
        """Test individual agent performance"""
        print(f"    🤖 Testing {agent_name}...")
        
        agent_results = {
            'agent': agent_name,
            'test_case': test_case_name,
            'questions': [],
            'average_response_time': 0,
            'success_rate': 0
        }
        
        total_time = 0
        successful_responses = 0
        
        for i, question in enumerate(questions, 1):
            print(f"      Q{i}: {question[:50]}...")
            
            start_time = time.time()
            try:
                response = agent_func(question, *args)
                end_time = time.time()
                response_time = end_time - start_time
                
                # Check if response indicates an error
                is_error = any(error_indicator in response for error_indicator in [
                    "Cannot connect to Ollama",
                    "Response timeout",
                    "not found in Ollama",
                    "Error:"
                ])
                
                if not is_error and len(response.strip()) > 20:  # Valid response
                    successful_responses += 1
                    status = "✅"
                else:
                    status = "⚠️ "
                
                print(f"         {status} Response time: {response_time:.1f}s")
                
                agent_results['questions'].append({
                    'question': question,
                    'response_time': response_time,
                    'response_length': len(response),
                    'is_error': is_error,
                    'response_preview': response[:100] + "..." if len(response) > 100 else response
                })
                
                total_time += response_time
                
                # Small delay between questions to avoid overwhelming Ollama
                time.sleep(1)
                
            except Exception as e:
                print(f"         ❌ Exception: {str(e)}")
                agent_results['questions'].append({
                    'question': question,
                    'response_time': 0,
                    'response_length': 0,
                    'is_error': True,
                    'error': str(e)
                })
        
        agent_results['average_response_time'] = total_time / len(questions) if questions else 0
        agent_results['success_rate'] = (successful_responses / len(questions)) * 100 if questions else 0
        
        print(f"         📊 Avg time: {agent_results['average_response_time']:.1f}s, Success: {agent_results['success_rate']:.0f}%")
        
        return agent_results
    
    def test_report_generation(self, test_case):
        """Test report generation for a test case"""
        print(f"    📄 Testing Report Generator...")
        
        start_time = time.time()
        try:
            report = agent_system.generate_report(
                test_case['user_data'],
                test_case['prediction'],
                test_case['confidence']
            )
            end_time = time.time()
            response_time = end_time - start_time
            
            is_error = "Error:" in report or len(report.strip()) < 50
            
            result = {
                'response_time': response_time,
                'report_length': len(report),
                'is_error': is_error,
                'report_preview': report[:200] + "..." if len(report) > 200 else report
            }
            
            status = "✅" if not is_error else "❌"
            print(f"         {status} Report time: {response_time:.1f}s, Length: {len(report)} chars")
            
            return result
            
        except Exception as e:
            print(f"         ❌ Exception: {str(e)}")
            return {
                'response_time': 0,
                'report_length': 0,
                'is_error': True,
                'error': str(e)
            }
    
    def run_test_case(self, test_case):
        """Run all tests for a single test case"""
        print(f"\n🧪 Testing: {test_case['name']}")
        print(f"   Patient: {test_case['user_data']['Age']}y {test_case['user_data']['Gender']}, "
              f"BMI {test_case['user_data']['BMI']}, Glucose {test_case['user_data']['Glucose']}")
        
        case_results = {
            'name': test_case['name'],
            'user_data': test_case['user_data'],
            'agents': [],
            'report': None,
            'timestamp': datetime.now().isoformat()
        }
        
        # Test Agent 1: Input Interpreter
        interpreter_results = self.test_agent_performance(
            "Input Interpreter",
            agent_system.chat_with_interpreter,
            test_case['test_questions']['interpreter'],
            test_case['name'],
            test_case['user_data']
        )
        case_results['agents'].append(interpreter_results)
        
        # Test Agent 2: Result Explainer  
        explainer_results = self.test_agent_performance(
            "Result Explainer",
            agent_system.chat_with_explainer,
            test_case['test_questions']['explainer'],
            test_case['name'],
            test_case['user_data'],
            test_case['prediction'],
            test_case['confidence']
        )
        case_results['agents'].append(explainer_results)
        
        # Test Agent 3: Lifestyle Recommender
        recommender_results = self.test_agent_performance(
            "Lifestyle Recommender", 
            agent_system.chat_with_recommender,
            test_case['test_questions']['recommender'],
            test_case['name'],
            test_case['user_data'],
            test_case['prediction']
        )
        case_results['agents'].append(recommender_results)
        
        # Test Agent 4: Report Generator
        report_results = self.test_report_generation(test_case)
        case_results['report'] = report_results
        
        return case_results
    
    def run_all_tests(self):
        """Run all test scenarios"""
        print("🩺 DIAPREDICT Live Integration Tests")
        print("=" * 70)
        
        # Check system readiness
        if not self.check_system_readiness():
            return False
        
        print(f"\n🚀 Starting tests with {len(self.test_cases)} scenarios...")
        
        # Run each test case
        for test_case in self.test_cases:
            try:
                case_results = self.run_test_case(test_case)
                self.results['test_cases'].append(case_results)
            except Exception as e:
                print(f"❌ Error in test case {test_case['name']}: {str(e)}")
                self.results['errors'].append({
                    'test_case': test_case['name'],
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        # Calculate overall performance metrics
        self.calculate_performance_metrics()
        
        # Print summary
        self.print_summary()
        
        return len(self.results['errors']) == 0
    
    def calculate_performance_metrics(self):
        """Calculate overall performance metrics"""
        all_response_times = []
        all_success_rates = []
        agent_performance = {}
        
        for case in self.results['test_cases']:
            for agent_result in case['agents']:
                agent_name = agent_result['agent']
                
                if agent_name not in agent_performance:
                    agent_performance[agent_name] = {
                        'response_times': [],
                        'success_rates': []
                    }
                
                agent_performance[agent_name]['response_times'].append(agent_result['average_response_time'])
                agent_performance[agent_name]['success_rates'].append(agent_result['success_rate'])
                
                all_response_times.append(agent_result['average_response_time'])
                all_success_rates.append(agent_result['success_rate'])
            
            # Include report generation times
            if case['report'] and not case['report']['is_error']:
                all_response_times.append(case['report']['response_time'])
        
        # Calculate overall metrics
        self.results['performance_metrics'] = {
            'overall_avg_response_time': sum(all_response_times) / len(all_response_times) if all_response_times else 0,
            'overall_success_rate': sum(all_success_rates) / len(all_success_rates) if all_success_rates else 0,
            'agent_performance': {}
        }
        
        # Calculate per-agent metrics
        for agent_name, data in agent_performance.items():
            self.results['performance_metrics']['agent_performance'][agent_name] = {
                'avg_response_time': sum(data['response_times']) / len(data['response_times']),
                'avg_success_rate': sum(data['success_rates']) / len(data['success_rates'])
            }
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 70)
        print("📊 TEST SUMMARY")
        print("=" * 70)
        
        # System status
        sys_check = self.results['system_check']
        print(f"🔧 System Status: {'✅ Ready' if sys_check['success'] else '❌ Not Ready'}")
        
        # Test cases summary
        print(f"🧪 Test Cases: {len(self.results['test_cases'])} completed")
        print(f"❌ Errors: {len(self.results['errors'])}")
        
        # Performance metrics
        metrics = self.results['performance_metrics']
        if metrics:
            print(f"\n⚡ Overall Performance:")
            print(f"   Average Response Time: {metrics['overall_avg_response_time']:.1f}s")
            print(f"   Overall Success Rate: {metrics['overall_success_rate']:.1f}%")
            
            print(f"\n🤖 Agent Performance:")
            for agent_name, perf in metrics['agent_performance'].items():
                print(f"   {agent_name}:")
                print(f"     • Avg Response Time: {perf['avg_response_time']:.1f}s")
                print(f"     • Success Rate: {perf['avg_success_rate']:.1f}%")
        
        # Performance expectations
        print(f"\n🎯 Performance Expectations:")
        print(f"   • Target Response Time: <30s per agent")
        print(f"   • Target Success Rate: >90%")
        
        # Recommendations based on results
        if metrics:
            avg_time = metrics['overall_avg_response_time']
            success_rate = metrics['overall_success_rate']
            
            print(f"\n💡 Recommendations:")
            if avg_time > 30:
                print(f"   ⚠️  Response times are slow ({avg_time:.1f}s). Consider:")
                print(f"      - Using a smaller model variant")
                print(f"      - Reducing max_tokens further")
                print(f"      - Checking system resources")
            else:
                print(f"   ✅ Response times are acceptable ({avg_time:.1f}s)")
            
            if success_rate < 90:
                print(f"   ⚠️  Success rate is low ({success_rate:.1f}%). Check:")
                print(f"      - Ollama service stability")
                print(f"      - Model availability")
                print(f"      - Network/timeout issues")
            else:
                print(f"   ✅ Success rate is good ({success_rate:.1f}%)")
    
    def save_results_to_file(self, filename=None):
        """Save test results to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_results_live_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Results saved to: {filename}")
        except Exception as e:
            print(f"\n❌ Failed to save results: {e}")


def run_manual_tests():
    """Run manual testing scenarios"""
    print("🔧 Manual Test Scenarios")
    print("-" * 70)
    
    # Test questions for each agent type
    manual_questions = {
        'Input Interpreter': [
            "What does Diabetes Pedigree Function mean?",
            "Is a BMI of 25.5 considered overweight?",
            "Are glucose levels of 95 mg/dL normal?"
        ],
        'Result Explainer': [
            "How does the AI model work?",
            "What factors are most important for diabetes prediction?",
            "What does a 70% confidence score mean?"
        ],
        'Lifestyle Recommender': [
            "What are the best exercises for diabetes prevention?",
            "Which foods should I avoid to prevent diabetes?",
            "How many hours of sleep do I need for optimal health?"
        ]
    }
    
    sample_user_data = {
        'Age': 35,
        'Gender': 'Female',
        'BMI': 25.5,
        'Glucose': 95,
        'BloodPressure': 70,
        'SkinThickness': 20,
        'Insulin': 85,
        'DiabetesPedigreeFunction': 0.4
    }
    
    print("📝 You can manually test these questions:")
    
    for agent_name, questions in manual_questions.items():
        print(f"\n🤖 {agent_name}:")
        for i, question in enumerate(questions, 1):
            print(f"   {i}. {question}")
    
    print(f"\n👤 Sample user data for testing:")
    for key, value in sample_user_data.items():
        print(f"   {key}: {value}")
    
    print(f"\n🚀 To test manually:")
    print(f"   1. Start the Streamlit app: streamlit run app.py")
    print(f"   2. Enter the sample data above")
    print(f"   3. Try the suggested questions in each agent tab")
    print(f"   4. Observe response times and quality")


if __name__ == "__main__":
    print("DIAPREDICT Live Integration Testing")
    print("=" * 70)
    print("This will test all 4 agents with actual Ollama responses")
    print("Estimated time: 10-15 minutes")
    
    choice = input("\nChoose test type:\n1. Automated live tests (full)\n2. Manual test scenarios (quick)\nEnter 1 or 2: ")
    
    if choice == "1":
        tester = LiveTestScenarios()
        success = tester.run_all_tests()
        
        # Save results
        save_choice = input("\nSave detailed results to file? (y/n): ")
        if save_choice.lower() == 'y':
            tester.save_results_to_file()
        
        if success:
            print("\n🎉 All tests completed successfully!")
        else:
            print("\n⚠️  Some tests had issues. Review the summary above.")
            
    elif choice == "2":
        run_manual_tests()
    else:
        print("Invalid choice. Please run again and select 1 or 2.")