"""
DIAPREDICT: Smart Diabetes Prediction System with 4 AI Agents
Complete redesign with tabbed interface, gender field, PDF reports, and context-aware agents
"""

import streamlit as st
import pandas as pd
import numpy as np
import pickle
import xgboost as xgb
import sqlite3
from datetime import datetime
from agents import agent_system
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import io

# Page configuration
st.set_page_config(
    page_title="DIAPREDICT: Smart Diabetes Prediction",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #1e3a8a;
        font-size: 3rem;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .agent-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        margin: 1rem 0;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 12px 24px;
        font-weight: 600;
    }
    
    .metric-card {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3b82f6;
    }
</style>
""", unsafe_allow_html=True)

def init_db():
    """Initialize database with updated schema"""
    conn = sqlite3.connect('diabetes_history.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            gender TEXT,
            glucose REAL,
            blood_pressure REAL,
            skin_thickness REAL,
            insulin REAL,
            bmi REAL,
            diabetes_pedigree_function REAL,
            age INTEGER,
            prediction INTEGER,
            confidence REAL,
            input_interpretation TEXT,
            result_explanation TEXT,
            lifestyle_recommendations TEXT,
            health_report TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def load_models():
    """Load scaler and model"""
    try:
        with open('scaler.pkl', 'rb') as f:
            scaler = pickle.load(f)
        with open('diabetes_xgb_model.pkl', 'rb') as f:
            model = pickle.load(f)
        return scaler, model
    except FileNotFoundError:
        st.error("⚠️ Model files not found! Run `preprocess_and_train.py` first.")
        return None, None

def save_prediction_to_db(user_inputs, prediction, confidence, agent_outputs):
    """Save prediction with all agent outputs"""
    try:
        conn = sqlite3.connect('diabetes_history.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO predictions (
                timestamp, gender, glucose, blood_pressure, skin_thickness,
                insulin, bmi, diabetes_pedigree_function, age, prediction,
                confidence, input_interpretation, result_explanation,
                lifestyle_recommendations, health_report
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            user_inputs.get('Gender', 'Not specified'),
            user_inputs['Glucose'],
            user_inputs['BloodPressure'],
            user_inputs['SkinThickness'],
            user_inputs['Insulin'],
            user_inputs['BMI'],
            user_inputs['DiabetesPedigreeFunction'],
            user_inputs['Age'],
            int(prediction),
            float(confidence),
            str(agent_outputs.get('interpretation', '')),
            str(agent_outputs.get('explanation', '')),
            str(agent_outputs.get('recommendations', '')),
            str(agent_outputs.get('report', ''))
        ))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Database error: {e}")
        return False

def generate_pdf_report(user_data, prediction_text, confidence, agent_outputs):
    """Generate PDF report"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1e3a8a'),
        spaceAfter=30,
        alignment=1
    )
    story.append(Paragraph("DIAPREDICT Health Assessment Report", title_style))
    story.append(Spacer(1, 0.3*inch))
    
    # Patient Info
    story.append(Paragraph("<b>Patient Information</b>", styles['Heading2']))
    patient_data = [
        ['Field', 'Value'],
        ['Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ['Gender', user_data.get('Gender', 'N/A')],
        ['Age', str(user_data.get('Age', 'N/A'))],
        ['BMI', f"{user_data.get('BMI', 'N/A'):.1f}"],
        ['Glucose', f"{user_data.get('Glucose', 'N/A')} mg/dL"],
    ]
    
    table = Table(patient_data, colWidths=[2*inch, 3*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(table)
    story.append(Spacer(1, 0.3*inch))
    
    # Prediction Result
    story.append(Paragraph("<b>Assessment Result</b>", styles['Heading2']))
    story.append(Paragraph(f"<b>Prediction:</b> {prediction_text}", styles['Normal']))
    story.append(Paragraph(f"<b>Confidence:</b> {confidence:.1f}%", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # Agent Outputs
    for section_title, content in agent_outputs.items():
        if content and section_title != 'interpretation':
            story.append(Paragraph(f"<b>{section_title.title()}</b>", styles['Heading2']))
            story.append(Paragraph(str(content), styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

def main():
    init_db()
    
    # Header
    st.markdown('<h1 class="main-title">🩺 DIAPREDICT</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #64748b; font-size: 1.2rem;">AI-Powered Diabetes Risk Assessment with 4 Specialized Agents</p>', unsafe_allow_html=True)
    
    # Load models
    scaler, model = load_models()
    if scaler is None or model is None:
        st.stop()
    
    # Main tabs
    tab_input, tab_results, tab_agent1, tab_agent2, tab_agent3, tab_agent4, tab_history = st.tabs([
        "📋 Input Data",
        "🎯 Prediction Results",
        "🔍 Input Interpreter",
        "📊 Result Explainer",
        "🏃 Lifestyle Recommender",
        "📄 Report Generator",
        "📚 Historical Reports"
    ])
    
    # Initialize session state
    if 'prediction_made' not in st.session_state:
        st.session_state.prediction_made = False
        st.session_state.user_inputs = {}
        st.session_state.prediction = None
        st.session_state.confidence = None
        st.session_state.prediction_text = ""
        st.session_state.agent_outputs = {}
    
    # TAB 1: Input Data
    with tab_input:
        st.markdown("### 🩺 Enter Health Metrics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            gender = st.selectbox(
                "👤 Gender",
                options=["Male", "Female", "Other"],
                help="Select your gender"
            )
            
            st.markdown("<small>📏 Range: 1-120 years</small>", unsafe_allow_html=True)
            age = st.number_input(
                "🎂 Age (years)",
                min_value=1,
                max_value=120,
                value=30,
                help="Your age in years"
            )
            
            st.markdown("<small>📏 Range: 40-300 mg/dL | Normal: 70-100</small>", unsafe_allow_html=True)
            glucose = st.number_input(
                "🩸 Glucose (mg/dL)",
                min_value=40,
                max_value=300,
                value=120,
                help="Normal fasting: 70-100 | Prediabetes: 100-125 | Diabetes: 126+"
            )
            
            st.markdown("<small>📏 Range: 40-130 mmHg | Normal: 60-80</small>", unsafe_allow_html=True)
            blood_pressure = st.number_input(
                "❤️ Blood Pressure (mmHg)",
                min_value=40,
                max_value=130,
                value=70,
                help="Diastolic | Normal: 60-80 | High: 80+"
            )
        
        with col2:
            st.markdown("<small>📏 Range: 10.0-60.0 | Normal: 18.5-24.9</small>", unsafe_allow_html=True)
            bmi = st.number_input(
                "⚖️ BMI",
                min_value=10.0,
                max_value=60.0,
                value=25.0,
                step=0.1,
                help="Normal: 18.5-24.9 | Overweight: 25-29.9 | Obese: 30+"
            )
            
            st.markdown("<small>📏 Range: 0-100 mm | Normal: 10-50</small>", unsafe_allow_html=True)
            skin_thickness = st.number_input(
                "👋 Skin Thickness (mm)",
                min_value=0,
                max_value=100,
                value=20,
                help="Triceps skin fold thickness"
            )
            
            st.markdown("<small>📏 Range: 0-900 μU/mL | Normal: 16-166</small>", unsafe_allow_html=True)
            insulin = st.number_input(
                "💉 Insulin (μU/mL)",
                min_value=0,
                max_value=900,
                value=80,
                help="2-hour serum insulin | Normal: 16-166"
            )
            
            st.markdown("<small>📏 Range: 0.0-3.0 | Typical: 0.3-2.0</small>", unsafe_allow_html=True)
            dpf = st.number_input(
                "🧬 Diabetes Pedigree Function",
                min_value=0.0,
                max_value=3.0,
                value=0.5,
                step=0.01,
                help="Genetic influence"
            )
        
        st.markdown("---")
        
        if st.button("🔍 Analyze Health Data", type="primary", use_container_width=True):
            # Collect inputs (without pregnancies)
            user_inputs = {
                'Gender': gender,
                'Glucose': glucose,
                'BloodPressure': blood_pressure,
                'SkinThickness': skin_thickness,
                'Insulin': insulin,
                'BMI': bmi,
                'DiabetesPedigreeFunction': dpf,
                'Age': age
            }
            
            # Make prediction (model expects pregnancies=0 for new approach)
            input_array = np.array([[0, glucose, blood_pressure, skin_thickness, insulin, bmi, dpf, age]])
            input_scaled = scaler.transform(input_array)
            prediction = model.predict(input_scaled)[0]
            prediction_proba = model.predict_proba(input_scaled)[0]
            confidence = prediction_proba[prediction] * 100
            prediction_text = "has diabetes" if prediction == 1 else "does not have diabetes"
            
            # Save to session state
            st.session_state.prediction_made = True
            st.session_state.user_inputs = user_inputs
            st.session_state.prediction = prediction
            st.session_state.confidence = confidence
            st.session_state.prediction_text = prediction_text
            st.session_state.agent_outputs = {}
            
            # Auto-save to database immediately
            try:
                save_prediction_to_db(
                    user_inputs,
                    prediction,
                    confidence,
                    {'interpretation': '', 'explanation': '', 'recommendations': '', 'report': ''}
                )
            except Exception as e:
                st.warning(f"Note: Could not save to database: {e}")
            
            st.success("✅ Analysis complete! View results in other tabs.")
            st.rerun()
    
    # TAB 2: Prediction Results
    with tab_results:
        if st.session_state.prediction_made:
            st.markdown("### 🎯 Diabetes Risk Assessment")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Prediction",
                    "Positive" if st.session_state.prediction == 1 else "Negative",
                    delta="High Risk" if st.session_state.prediction == 1 else "Low Risk"
                )
            
            with col2:
                st.metric(
                    "Confidence",
                    f"{st.session_state.confidence:.1f}%"
                )
            
            with col3:
                st.metric(
                    "Risk Level",
                    "High" if st.session_state.prediction == 1 else "Low"
                )
            
            st.markdown("---")
            
            if st.session_state.prediction == 0:
                st.success("""
                ### ✅ Good News!
                Based on your health metrics, our AI model predicts that you are **NOT at risk** for diabetes.
                However, maintaining healthy lifestyle habits is important for prevention.
                """)
            else:
                st.warning("""
                ### ⚠️ Important Alert
                Based on your health metrics, our AI model predicts that you **may be at risk** for diabetes.
                Please consult with healthcare professionals for proper diagnosis and treatment.
                """)
            
            # Display input summary
            with st.expander("📄 View Health Metrics Summary"):
                df = pd.DataFrame([st.session_state.user_inputs]).T
                df.columns = ['Value']
                st.dataframe(df, use_container_width=True)
        else:
            st.info("👈 Please enter your health data in the 'Input Data' tab first.")
    
    # TAB 3: Agent 1 - Input Interpreter (Interactive Chat)
    with tab_agent1:
        st.markdown('<div class="agent-card"><h3>🔍 Agent 1: Input Interpreter</h3><p>Ask questions about your health metrics</p></div>', unsafe_allow_html=True)
        
        if st.session_state.prediction_made:
            st.markdown("### 💬 Chat with Health Data Interpreter")
            st.info("Ask me about your health metrics, normal ranges, or concerning values.")
            
            st.markdown("**📝 Example questions:**")
            st.markdown("- Is my glucose level normal?\n- What does Diabetes Pedigree Function mean?\n- Which of my values are most concerning?\n- Are my blood pressure and BMI in a healthy range?")
            
            if 'agent1_chat' not in st.session_state:
                st.session_state.agent1_chat = []
            
            for chat in st.session_state.agent1_chat:
                st.markdown(f"**You:** {chat['question']}")
                st.info(f"**Agent:** {chat['answer']}")
                st.markdown("---")
            
            with st.form(key='agent1_form', clear_on_submit=True):
                question = st.text_input("Your question:", placeholder="E.g., Is my glucose level normal?")
                submit = st.form_submit_button("💬 Ask")
                
                if submit and question.strip():
                    with st.spinner("🤔 Analyzing..."):
                        try:
                            answer = agent_system.chat_with_interpreter(question, st.session_state.user_inputs)
                            st.session_state.agent1_chat.append({'question': question, 'answer': answer})
                            # Save interpretation to agent outputs
                            st.session_state.agent_outputs['interpretation'] = answer
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
        else:
            st.info("👈 Complete prediction in 'Input Data' tab first.")
    
    # TAB 4: Agent 2 - Result Explainer (Interactive Chat)
    with tab_agent2:
        st.markdown('<div class="agent-card"><h3>📊 Agent 2: Result Explainer</h3><p>Ask questions about your prediction</p></div>', unsafe_allow_html=True)
        
        if st.session_state.prediction_made:
            st.markdown("### 💬 Chat with Result Explainer")
            st.info("Ask me about the prediction, risk factors, or what the results mean.")
            
            st.markdown("**📝 Example questions:**")
            st.markdown("- Why did I get this result?\n- What are the top 3 factors that increased my risk?\n- What does a confidence of X% mean for me?\n- How reliable is this prediction in my case?")
            
            if 'agent2_chat' not in st.session_state:
                st.session_state.agent2_chat = []
            
            for chat in st.session_state.agent2_chat:
                st.markdown(f"**You:** {chat['question']}")
                st.info(f"**Agent:** {chat['answer']}")
                st.markdown("---")
            
            with st.form(key='agent2_form', clear_on_submit=True):
                question = st.text_input("Your question:", placeholder="E.g., Why did I get this result?")
                submit = st.form_submit_button("💬 Ask")
                
                if submit and question.strip():
                    with st.spinner("🤔 Analyzing..."):
                        try:
                            answer = agent_system.chat_with_explainer(question, st.session_state.user_inputs, st.session_state.prediction_text, st.session_state.confidence)
                            st.session_state.agent2_chat.append({'question': question, 'answer': answer})
                            # Save explanation to agent outputs
                            st.session_state.agent_outputs['explanation'] = answer
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
        else:
            st.info("👈 Complete prediction in 'Input Data' tab first.")
    
    # TAB 5: Agent 3 - Lifestyle Recommender (Interactive Chat)
    with tab_agent3:
        st.markdown('<div class="agent-card"><h3>🏃 Agent 3: Lifestyle Recommender</h3><p>Ask about diet, exercise, and healthy habits</p></div>', unsafe_allow_html=True)
        
        if st.session_state.prediction_made:
            st.markdown("### 💬 Chat with Lifestyle Coach")
            st.info("Ask me about diet, exercise, prevention, or healthy lifestyle changes.")
            
            st.markdown("**📝 Example questions:**")
            st.markdown("- What kind of exercise do you recommend for someone like me?\n- What foods should I eat more often, and which should I avoid?\n- Can you suggest 3 daily habits to lower my diabetes risk?\n- How much weight should I aim to lose to reach a healthier BMI?")
            
            if 'agent3_chat' not in st.session_state:
                st.session_state.agent3_chat = []
            
            for chat in st.session_state.agent3_chat:
                st.markdown(f"**You:** {chat['question']}")
                st.info(f"**Agent:** {chat['answer']}")
                st.markdown("---")
            
            with st.form(key='agent3_form', clear_on_submit=True):
                question = st.text_input("Your question:", placeholder="E.g., What foods should I eat?")
                submit = st.form_submit_button("💬 Ask")
                
                if submit and question.strip():
                    with st.spinner("🤔 Thinking..."):
                        try:
                            answer = agent_system.chat_with_recommender(question, st.session_state.user_inputs, st.session_state.prediction_text)
                            st.session_state.agent3_chat.append({'question': question, 'answer': answer})
                            # Save recommendations to agent outputs
                            st.session_state.agent_outputs['recommendations'] = answer
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
        else:
            st.info("👈 Complete prediction in 'Input Data' tab first.")
    
    # TAB 6: Agent 4 - Report Generator
    with tab_agent4:
        st.markdown('<div class="agent-card"><h3>📄 Agent 4: Report Generator</h3><p>Creates comprehensive health assessment report</p></div>', unsafe_allow_html=True)
        
        if st.session_state.prediction_made:
            col_a, col_b = st.columns(2)
            
            with col_a:
                if st.button("🚀 Generate Health Report", key="agent4_btn"):
                    with st.spinner("🧠 AI compiling your report..."):
                        try:
                            result = agent_system.generate_report(
                                st.session_state.user_inputs,
                                st.session_state.prediction_text,
                                st.session_state.confidence
                            )
                            st.session_state.agent_outputs['report'] = result
                            
                            # Save to database
                            save_prediction_to_db(
                                st.session_state.user_inputs,
                                st.session_state.prediction,
                                st.session_state.confidence,
                                st.session_state.agent_outputs
                            )
                            
                            st.success("Report generated and saved!")
                        except Exception as e:
                            st.error(f"Error: {e}")
            
            with col_b:
                if 'report' in st.session_state.agent_outputs:
                    # Generate PDF
                    pdf_buffer = generate_pdf_report(
                        st.session_state.user_inputs,
                        st.session_state.prediction_text,
                        st.session_state.confidence,
                        st.session_state.agent_outputs
                    )
                    
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=pdf_buffer,
                        file_name=f"diabetes_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
            
            if 'report' in st.session_state.agent_outputs:
                st.markdown("---")
                st.markdown("### 📊 Comprehensive Health Report")
                st.markdown(str(st.session_state.agent_outputs['report']))
        else:
            st.info("👈 Complete prediction in 'Input Data' tab first.")
    
    # TAB 7: Historical Reports
    with tab_history:
        st.markdown("### 📚 Historical Assessment Reports")
        
        try:
            conn = sqlite3.connect('diabetes_history.db')
            
            # Get summary
            history_df = pd.read_sql_query(
                """SELECT 
                    id,
                    timestamp as 'Date & Time',
                    gender as 'Gender',
                    age as 'Age',
                    bmi as 'BMI',
                    glucose as 'Glucose',
                    CASE 
                        WHEN prediction = 1 THEN '⚠️ Positive'
                        ELSE '✅ Negative'
                    END as 'Result',
                    confidence as 'Confidence (%)'
                FROM predictions 
                ORDER BY timestamp DESC 
                LIMIT 20""",
                conn
            )
            
            if not history_df.empty:
                st.dataframe(history_df.drop('id', axis=1), use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                # View detailed report
                selected_id = st.selectbox(
                    "Select a report to view details:",
                    options=history_df['id'].tolist(),
                    format_func=lambda x: f"Report from {history_df[history_df['id']==x]['Date & Time'].values[0]}"
                )
                
                if selected_id:
                    report_detail = pd.read_sql_query(
                        f"SELECT * FROM predictions WHERE id = {selected_id}",
                        conn
                    ).iloc[0]
                    
                    st.markdown("### 📄 Detailed Report")
                    
                    # Patient info
                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("Gender", report_detail['gender'])
                    col2.metric("Age", report_detail['age'])
                    col3.metric("BMI", f"{report_detail['bmi']:.1f}")
                    col4.metric("Result", "Positive" if report_detail['prediction'] == 1 else "Negative")
                    
                    # Agent outputs
                    if report_detail['health_report']:
                        with st.expander("📊 Full Health Report", expanded=True):
                            st.markdown(report_detail['health_report'])
                    
                    if report_detail['lifestyle_recommendations']:
                        with st.expander("💪 Lifestyle Recommendations"):
                            st.markdown(report_detail['lifestyle_recommendations'])
            else:
                st.info("📋 No historical reports yet. Complete an assessment to get started!")
            
            conn.close()
            
        except Exception as e:
            st.error(f"Error loading history: {e}")
    
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 12px;">
            <h2 style="color: white; margin: 0;">🩺 DIAPREDICT</h2>
            <p style="color: white; margin: 0.5rem 0 0 0;">AI Health Assessment</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🤖 AI Agent System")
        st.info("""
        **4 Specialized Agents:**
        
        1. 🔍 **Input Interpreter**
           Analyzes your health data
        
        2. 📊 **Result Explainer**
           Explains predictions
        
        3. 🏃 **Lifestyle Recommender**
           Creates personalized plans
        
        4. 📄 **Report Generator**
           Generates PDF reports
        """)
        
        st.markdown("---")
        st.warning("""
        ### ⚠️ Medical Disclaimer
        
        This tool is for educational purposes only. Always consult healthcare professionals for medical decisions.
        """)

if __name__ == "__main__":
    main()
