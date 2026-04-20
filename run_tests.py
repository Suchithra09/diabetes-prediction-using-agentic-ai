"""
DIAPREDICT: Simple Test Runner
Quick testing script for individual components and agents
"""

import sys
import time
import os

def test_basic_imports():
    """Test that all modules can be imported"""
    print("🔍 Testing basic imports...")
    
    try:
        import agents
        print("  ✅ agents.py imported successfully")
    except ImportError as e:
        print(f"  ❌ Failed to import agents.py: {e}")
        return False
    
    try:
        import app
        print("  ✅ app.py imported successfully")
    except ImportError as e:
        print(f"  ❌ Failed to import app.py: {e}")
        return False
    
    try:
        from agents import agent_system
        print("  ✅ agent_system imported successfully")
    except ImportError as e:
        print(f"  ❌ Failed to import agent_system: {e}")
        return False
    
    return True

def test_ollama_connection():
    """Test Ollama connection"""
    print("\n🔍 Testing Ollama connection...")
    
    try:
        from agents import test_ollama_connection
        success, message = test_ollama_connection()
        
        if success:
            print(f"  ✅ {message}")
            return True
        else:
            print(f"  ❌ {message}")
            return False
            
    except Exception as e:
        print(f"  ❌ Error testing Ollama: {e}")
        return False

def test_single_agent(agent_name, test_func, *args):
    """Test a single agent with sample data"""
    print(f"\n🤖 Testing {agent_name}...")
    
    sample_question = "What does this mean for my health?"
    
    try:
        start_time = time.time()
        response = test_func(sample_question, *args)
        end_time = time.time()
        
        response_time = end_time - start_time
        
        # Check if response looks valid
        if "Error:" in response or "Cannot connect" in response or len(response.strip()) < 10:
            print(f"  ❌ Invalid response: {response[:50]}...")
            return False
        else:
            print(f"  ✅ Valid response in {response_time:.1f}s")
            print(f"     Preview: {response[:80]}...")
            return True
            
    except Exception as e:
        print(f"  ❌ Exception: {e}")
        return False

def test_all_agents():
    """Test all 4 agents with sample data"""
    print("\n🤖 Testing all agents...")
    
    # Sample test data
    sample_user_data = {
        'Age': 35,
        'Gender': 'Female',
        'BMI': 26.2,
        'Glucose': 110,
        'BloodPressure': 75,
        'SkinThickness': 22,
        'Insulin': 90,
        'DiabetesPedigreeFunction': 0.5
    }
    
    sample_prediction = "does not have diabetes"
    sample_confidence = 72.3
    
    try:
        from agents import agent_system
        
        # Test Agent 1
        success1 = test_single_agent(
            "Input Interpreter",
            agent_system.chat_with_interpreter,
            sample_user_data
        )
        
        # Test Agent 2
        success2 = test_single_agent(
            "Result Explainer",
            agent_system.chat_with_explainer,
            sample_user_data,
            sample_prediction,
            sample_confidence
        )
        
        # Test Agent 3
        success3 = test_single_agent(
            "Lifestyle Recommender",
            agent_system.chat_with_recommender,
            sample_user_data,
            sample_prediction
        )
        
        # Test Agent 4
        print(f"\n🤖 Testing Report Generator...")
        try:
            start_time = time.time()
            report = agent_system.generate_report(
                sample_user_data,
                sample_prediction,
                sample_confidence
            )
            end_time = time.time()
            response_time = end_time - start_time
            
            if len(report.strip()) > 50 and "Error:" not in report:
                print(f"  ✅ Report generated in {response_time:.1f}s ({len(report)} chars)")
                success4 = True
            else:
                print(f"  ❌ Invalid report: {report[:50]}...")
                success4 = False
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
            success4 = False
        
        return success1 and success2 and success3 and success4
        
    except Exception as e:
        print(f"  ❌ Error testing agents: {e}")
        return False

def test_database_operations():
    """Test basic database operations"""
    print("\n💾 Testing database operations...")
    
    try:
        from app import init_db, save_prediction_to_db
        
        # Test database initialization
        init_db()
        print("  ✅ Database initialization successful")
        
        # Test data saving (with mock data)
        sample_inputs = {
            'Gender': 'Female',
            'Glucose': 110,
            'BloodPressure': 75,
            'SkinThickness': 22,
            'Insulin': 90,
            'BMI': 26.2,
            'DiabetesPedigreeFunction': 0.5,
            'Age': 35
        }
        
        sample_agent_outputs = {
            'interpretation': 'Test interpretation',
            'explanation': 'Test explanation',
            'recommendations': 'Test recommendations',
            'report': 'Test report'
        }
        
        result = save_prediction_to_db(sample_inputs, 0, 75.0, sample_agent_outputs)
        
        if result:
            print("  ✅ Database save operation successful")
            return True
        else:
            print("  ❌ Database save operation failed")
            return False
            
    except Exception as e:
        print(f"  ❌ Database test error: {e}")
        return False

def test_file_existence():
    """Test that required files exist"""
    print("\n📁 Checking required files...")
    
    required_files = [
        'agents.py',
        'app.py', 
        'diabetes.csv',
        'requirements.txt',
        'scaler.pkl',
        'diabetes_xgb_model.pkl'
    ]
    
    all_exist = True
    
    for filename in required_files:
        if os.path.exists(filename):
            print(f"  ✅ {filename}")
        else:
            print(f"  ❌ {filename} (missing)")
            all_exist = False
    
    return all_exist

def run_quick_tests():
    """Run quick tests of all components"""
    print("DIAPREDICT Quick Test Suite")
    print("=" * 50)
    
    tests = [
        ("File Existence", test_file_existence),
        ("Basic Imports", test_basic_imports),
        ("Ollama Connection", test_ollama_connection),
        ("Database Operations", test_database_operations),
        ("All Agents", test_all_agents)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print(f"\n{'='*50}")
    print("📊 TEST SUMMARY")
    print(f"{'='*50}")
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready.")
        return True
    else:
        print(f"\n⚠️  {total - passed} tests failed. Please check the issues above.")
        return False

def run_individual_test():
    """Allow user to run individual tests"""
    print("\nIndividual Test Options:")
    print("1. Test Ollama connection")
    print("2. Test Input Interpreter")
    print("3. Test Result Explainer")
    print("4. Test Lifestyle Recommender")
    print("5. Test Report Generator")
    print("6. Test database operations")
    
    choice = input("\nSelect test (1-6): ")
    
    sample_data = {
        'Age': 35, 'Gender': 'Female', 'BMI': 26.2, 'Glucose': 110,
        'BloodPressure': 75, 'SkinThickness': 22, 'Insulin': 90,
        'DiabetesPedigreeFunction': 0.5
    }
    
    if choice == "1":
        test_ollama_connection()
    elif choice == "2":
        try:
            from agents import agent_system
            test_single_agent("Input Interpreter", agent_system.chat_with_interpreter, sample_data)
        except Exception as e:
            print(f"❌ Error: {e}")
    elif choice == "3":
        try:
            from agents import agent_system
            test_single_agent("Result Explainer", agent_system.chat_with_explainer, 
                             sample_data, "does not have diabetes", 75.0)
        except Exception as e:
            print(f"❌ Error: {e}")
    elif choice == "4":
        try:
            from agents import agent_system
            test_single_agent("Lifestyle Recommender", agent_system.chat_with_recommender,
                             sample_data, "does not have diabetes")
        except Exception as e:
            print(f"❌ Error: {e}")
    elif choice == "5":
        try:
            from agents import agent_system
            print("\n🤖 Testing Report Generator...")
            start_time = time.time()
            report = agent_system.generate_report(sample_data, "does not have diabetes", 75.0)
            end_time = time.time()
            print(f"✅ Report generated in {end_time - start_time:.1f}s")
            print(f"Preview: {report[:200]}...")
        except Exception as e:
            print(f"❌ Error: {e}")
    elif choice == "6":
        test_database_operations()
    else:
        print("Invalid choice")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "individual":
        run_individual_test()
    else:
        print("DIAPREDICT Test Runner")
        print("=" * 50)
        print("Choose test type:")
        print("1. Quick test (all components)")
        print("2. Individual test")
        
        choice = input("\nEnter 1 or 2: ")
        
        if choice == "1":
            run_quick_tests()
        elif choice == "2":
            run_individual_test()
        else:
            print("Invalid choice. Running quick tests...")
            run_quick_tests()