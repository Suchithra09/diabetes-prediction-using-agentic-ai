"""
Quick test script for interactive agents
Run this to verify speed and context boundaries
"""

from agents import agent_system
import time

# Test data
test_data = {
    'Gender': 'Male',
    'Age': 35,
    'BMI': 28.5,
    'Glucose': 140,
    'BloodPressure': 85,
    'Insulin': 100,
    'SkinThickness': 25,
    'DiabetesPedigreeFunction': 0.6
}

prediction = "has diabetes"
confidence = 75.5

print("="*70)
print("DIAPREDICT - Agent Speed Test")
print("="*70)

# Test 1: Input Interpreter
print("\n🔍 Agent 1: Input Interpreter")
print("-" * 70)
questions = [
    "Is my glucose level normal?",
    "What about my diet?"  # Should redirect
]

for q in questions:
    print(f"\nQ: {q}")
    start = time.time()
    answer = agent_system.chat_with_interpreter(q, test_data)
    elapsed = time.time() - start
    print(f"A: {answer}")
    print(f"⏱️  Time: {elapsed:.1f}s")

# Test 2: Result Explainer
print("\n\n📊 Agent 2: Result Explainer")
print("-" * 70)
questions = [
    "Why did I get this result?",
    "What foods should I eat?"  # Should redirect
]

for q in questions:
    print(f"\nQ: {q}")
    start = time.time()
    answer = agent_system.chat_with_explainer(q, test_data, prediction, confidence)
    elapsed = time.time() - start
    print(f"A: {answer}")
    print(f"⏱️  Time: {elapsed:.1f}s")

# Test 3: Lifestyle Recommender
print("\n\n🏃 Agent 3: Lifestyle Recommender")
print("-" * 70)
questions = [
    "What foods should I eat?",
    "What's my prediction?"  # Should redirect
]

for q in questions:
    print(f"\nQ: {q}")
    start = time.time()
    answer = agent_system.chat_with_recommender(q, test_data, prediction)
    elapsed = time.time() - start
    print(f"A: {answer}")
    print(f"⏱️  Time: {elapsed:.1f}s")

# Test 4: Report Generator
print("\n\n📄 Agent 4: Report Generator")
print("-" * 70)
print("Generating report...")
start = time.time()
report = agent_system.generate_report(test_data, prediction, confidence)
elapsed = time.time() - start
print(report)
print(f"\n⏱️  Time: {elapsed:.1f}s")

print("\n" + "="*70)
print("✅ Test complete!")
print("="*70)
print("\nExpected times:")
print("- Agents 1-3: 10-20 seconds each")
print("- Agent 4: 25-40 seconds")
