import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time

from database import db
from ai_engine import ai_engine
from content_selector import content_selector
from feedback_generator import feedback_generator
import config

# Page configuration
st.set_page_config(
    page_title="Adaptive Math Tutor",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .question-box {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'student_id' not in st.session_state:
        st.session_state.student_id = None
    if 'session_id' not in st.session_state:
        st.session_state.session_id = None
    if 'current_topic' not in st.session_state:
        st.session_state.current_topic = None
    if 'current_question' not in st.session_state:
        st.session_state.current_question = None
    if 'question_start_time' not in st.session_state:
        st.session_state.question_start_time = None
    if 'attempt_number' not in st.session_state:
        st.session_state.attempt_number = 1
    if 'show_feedback' not in st.session_state:
        st.session_state.show_feedback = False
    if 'feedback_data' not in st.session_state:
        st.session_state.feedback_data = None
    if 'questions_in_session' not in st.session_state:
        st.session_state.questions_in_session = 0
    if 'page' not in st.session_state:
        st.session_state.page = 'login'

init_session_state()

# ==================== HELPER FUNCTIONS ====================

def display_feedback(feedback_data):
    """Display feedback message"""
    if not feedback_data:
        return
    
    feedback_type = feedback_data.get('type', 'info')
    title = feedback_data.get('title', 'Feedback')
    messages = feedback_data.get('messages', [])
    icon = feedback_data.get('icon', '💬')
    
    # Choose style based on type
    if feedback_type == 'success':
        st.success(f"{icon} **{title}**")
    elif feedback_type == 'error':
        st.error(f"{icon} **{title}**")
    elif feedback_type == 'achievement':
        st.balloons()
        st.success(f"{icon} **{title}**")
    else:
        st.info(f"{icon} **{title}**")
    
    # Display messages
    for msg in messages:
        st.write(msg)
    
    # Show explanation if available
    if feedback_data.get('explanation'):
        with st.expander("📖 See Explanation"):
            st.write(feedback_data['explanation'])

def get_student_stats(student_id):
    """Get student statistics for display"""
    student = db.get_student(student_id)
    metrics = db.get_performance_metrics(student_id)
    
    return {
        'name': student.get('name', 'Student'),
        'learner_type': student.get('learner_type', 'Unknown'),
        'total_questions': student.get('total_questions', 0),
        'overall_accuracy': student.get('overall_accuracy', 0) * 100,
        'avg_time': metrics.get('avg_time', 0),
        'avg_hints': metrics.get('avg_hints', 0)
    }

def calculate_time_spent():
    """Calculate time spent on current question"""
    if st.session_state.question_start_time:
        return int((datetime.now() - st.session_state.question_start_time).total_seconds())
    return 0

# ==================== PAGE: LOGIN ====================

def page_login():
    """Student login/selection page"""
    st.markdown('<h1 class="main-header">🧮 Adaptive Math Tutor</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style='text-align: center; margin-bottom: 2rem;'>
        <h3>Welcome to Your Personalized Learning Experience!</h3>
        <p>AI-powered math tutoring that adapts to YOUR learning style</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.subheader("Student Login")
        
        # Get list of students
        students = db.get_all_students()
        
        if not students:
            st.warning("No students found in database. Please run data preprocessing first.")
            st.code("python src/data_preprocessing.py")
            return
        
        # Create student selection
        student_options = {f"{s['name']} ({s['student_id']})": s['student_id'] 
                          for s in students[:50]}  # Show first 50 students
        
        selected = st.selectbox(
            "Select your name:",
            options=list(student_options.keys())
        )
        
        # Login button
        if st.button("🚀 Start Learning", type="primary", use_container_width=True):
            st.session_state.student_id = student_options[selected]
            st.session_state.page = 'dashboard'
            st.rerun()
        
        st.markdown("---")
        
        # Demo accounts
        with st.expander("ℹ️ About This System"):
            st.write("""
            This adaptive learning system:
            - 📊 Tracks your performance in real-time
            - 🧠 Uses AI to understand your learning style
            - 🎯 Adapts difficulty to match your level
            - 💡 Provides personalized hints and feedback
            - 🏆 Celebrates your progress with achievements
            """)

# ==================== PAGE: DASHBOARD ====================

def page_dashboard():
    """Main dashboard with topic selection"""
    student_id = st.session_state.student_id
    stats = get_student_stats(student_id)
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f'<h1 class="main-header">Welcome back, {stats["name"]}! 👋</h1>', 
                   unsafe_allow_html=True)
    with col2:
        if st.button("🚪 Logout"):
            st.session_state.student_id = None
            st.session_state.page = 'login'
            st.rerun()
    
    # Student stats
    st.subheader("📊 Your Performance Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Learner Type",
            stats['learner_type'],
            help="Your current learning profile"
        )
    
    with col2:
        st.metric(
            "Overall Accuracy",
            f"{stats['overall_accuracy']:.1f}%",
            help="Percentage of correct answers"
        )
    
    with col3:
        st.metric(
            "Questions Completed",
            stats['total_questions'],
            help="Total questions you've attempted"
        )
    
    with col4:
        st.metric(
            "Avg. Time",
            f"{stats['avg_time']:.0f}s",
            help="Average time per question"
        )
    
    st.markdown("---")
    
    # Topic selection
    st.subheader("🎯 Choose a Topic to Practice")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class='metric-card'>
            <h3>📊 Fractions</h3>
            <p>Addition, subtraction, multiplication, and division of fractions</p>
        </div>
        """, unsafe_allow_html=True)
        
        mastery = db.get_topic_mastery(student_id, 'fractions')
        st.progress(mastery / 100)
        st.caption(f"Mastery: {mastery:.1f}%")
        
        if st.button("Practice Fractions", key="btn_fractions", use_container_width=True):
            st.session_state.current_topic = 'fractions'
            st.session_state.session_id = db.create_session(student_id, 'fractions')
            st.session_state.page = 'quiz'
            st.session_state.questions_in_session = 0
            st.rerun()
    
    with col2:
        st.markdown("""
        <div class='metric-card'>
            <h3>🔢 Algebra</h3>
            <p>Solving equations, simplifying expressions, and variables</p>
        </div>
        """, unsafe_allow_html=True)
        
        mastery = db.get_topic_mastery(student_id, 'algebra')
        st.progress(mastery / 100)
        st.caption(f"Mastery: {mastery:.1f}%")
        
        if st.button("Practice Algebra", key="btn_algebra", use_container_width=True):
            st.session_state.current_topic = 'algebra'
            st.session_state.session_id = db.create_session(student_id, 'algebra')
            st.session_state.page = 'quiz'
            st.session_state.questions_in_session = 0
            st.rerun()
    
    with col3:
        st.markdown("""
        <div class='metric-card'>
            <h3>📐 Geometry</h3>
            <p>Shapes, angles, area, and perimeter (Coming Soon)</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.progress(0)
        st.caption(f"Mastery: 0%")
        
        st.button("Coming Soon", key="btn_geometry", disabled=True, use_container_width=True)
    
    st.markdown("---")
    
    # Progress by topic
    st.subheader("📈 Your Learning Journey")
    
    # Get topic-wise performance
    topics_data = []
    for topic_key, topic_name in config.TOPICS.items():
        attempts = db.get_topic_attempts(student_id, topic_key)
        if attempts:
            correct = sum(1 for a in attempts if a['is_correct'])
            accuracy = (correct / len(attempts)) * 100
            topics_data.append({
                'Topic': topic_name,
                'Attempts': len(attempts),
                'Correct': correct,
                'Accuracy': accuracy
            })
    
    if topics_data:
        df = pd.DataFrame(topics_data)
        
        fig = px.bar(df, x='Topic', y='Accuracy', 
                    title='Accuracy by Topic',
                    color='Accuracy',
                    color_continuous_scale='Blues')
        fig.update_layout(yaxis_range=[0, 100])
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Start practicing to see your progress!")
    
    # Insights
    insights = ai_engine.get_learner_insights(student_id)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💪 Your Strengths")
        if insights['strengths']:
            for strength in insights['strengths']:
                st.success(f"✅ {strength}")
        else:
            st.info("Keep practicing to discover your strengths!")
    
    with col2:
        st.subheader("📚 Areas to Improve")
        if insights['areas_to_improve']:
            for area in insights['areas_to_improve']:
                st.warning(f"📖 {area}")
        else:
            st.info("You're doing great across all topics!")
    
    # Recommendations
    if insights['recommendations']:
        st.subheader("💡 Personalized Recommendations")
        for rec in insights['recommendations']:
            st.info(f"• {rec}")

# ==================== PAGE: QUIZ ====================

def page_quiz():
    """Quiz interface with adaptive questions"""
    student_id = st.session_state.student_id
    topic = st.session_state.current_topic
    session_id = st.session_state.session_id
    
    # Header
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.title(f"📝 {config.TOPICS.get(topic, topic).title()} Quiz")
    
    with col2:
        if st.button("📊 View Progress"):
            st.session_state.page = 'progress'
            st.rerun()
    
    with col3:
        if st.button("🏠 Back to Dashboard"):
            db.end_session(session_id)
            st.session_state.page = 'dashboard'
            st.session_state.current_question = None
            st.rerun()
    
    # Session stats
    session = db.sessions.find_one({'session_id': session_id})
    if session:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Questions", session.get('questions_attempted', 0))
        with col2:
            st.metric("Correct", session.get('questions_correct', 0))
        with col3:
            accuracy = 0
            if session.get('questions_attempted', 0) > 0:
                accuracy = (session.get('questions_correct', 0) / 
                           session.get('questions_attempted', 0)) * 100
            st.metric("Accuracy", f"{accuracy:.0f}%")
    
    st.markdown("---")
    
    # Load or generate question
    if st.session_state.current_question is None:
        question = content_selector.select_next_question(student_id, topic, session_id)
        
        if not question:
            st.error("No questions available for this topic. Please contact administrator.")
            return
        
        st.session_state.current_question = question
        st.session_state.question_start_time = datetime.now()
        st.session_state.attempt_number = 1
        st.session_state.show_feedback = False
    
    question = st.session_state.current_question
    
    # Display question
    st.markdown(f"""
    <div class='question-box'>
        <h3>Question {st.session_state.questions_in_session + 1}</h3>
        <h2>{question['question_text']}</h2>
        <p style='color: #666;'>Difficulty: {question['difficulty']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Show timer
    time_elapsed = calculate_time_spent()
    st.caption(f"⏱️ Time: {time_elapsed} seconds")
    
    
    if st.session_state.show_feedback and st.session_state.feedback_data:
        display_feedback(st.session_state.feedback_data)
        
        if st.session_state.feedback_data.get('show_next_button'):
            if st.button("➡️ Next Question", type="primary", use_container_width=True):
                st.session_state.current_question = None
                st.session_state.show_feedback = False
                st.session_state.feedback_data = None
                st.session_state.questions_in_session += 1
            
            # Show progress update every 5 questions
                if st.session_state.questions_in_session % 5 == 0:
                    progress_feedback = feedback_generator.generate_progress_feedback(
                    student_id, session
                    )
                    if progress_feedback:
                        display_feedback(progress_feedback)
                        time.sleep(2)
                st.rerun()
            return  # Don't show input when showing next button
    
        if st.session_state.feedback_data.get('show_solution'):
            with st.expander("💡 Show Solution", expanded=True):
                st.markdown(f"### ✅ Correct Answer: **{question['correct_answer']}**")
                st.markdown("---")
                explanation = question.get('explanation', '')
                if explanation:
                    st.markdown("**Step-by-step solution:**")
                    st.write(explanation)
            
            # Show what user answered
                if 'user_answer' in st.session_state.feedback_data:
                    st.markdown("---")
                    st.info(f"💡 Your answer: **{st.session_state.feedback_data['user_answer']}**")
        
            if st.button("➡️ Next Question", key="next_after_solution", type="primary", use_container_width=True):
                st.session_state.current_question = None
                st.session_state.show_feedback = False
                st.session_state.feedback_data = None
                st.session_state.questions_in_session += 1
                st.rerun()
            return

    col1, col2 = st.columns([3, 1])

    with col1:
        answer = st.text_input(
        "Your answer:",
        key=f"answer_{question['question_id']}_{st.session_state.attempt_number}",
        placeholder="Type your answer here..."
        )

    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        submit = st.button("✓ Submit", type="primary", use_container_width=True)

# Hint button
    if question.get('hints_enabled', True):
        if st.button("💡 Show Hint"):
            hint = feedback_generator.generate_hint(question, student_id, time_elapsed)
            st.info(hint)

# Process answer
    if submit and answer:
        time_spent = calculate_time_spent()
    
    # PROPER ANSWER VALIDATION FUNCTION
        def validate_answer(user_answer, correct_answer, topic):
            import re
            from fractions import Fraction
        
            user_answer = user_answer.strip().replace(' ', '')
            correct_answer = str(correct_answer).strip().replace(' ', '')
        
            try:
                if topic == 'fractions':
                    try:
                        user_frac = Fraction(user_answer)
                        correct_frac = Fraction(correct_answer)
                        return user_frac == correct_frac
                    except:
                        return user_answer.lower() == correct_answer.lower()
            
                elif topic == 'algebra':
                    def normalize_algebra(expr):
                        expr = expr.replace(' ', '').lower()
                        x_match = re.search(r'([+-]?\d*)x', expr)
                        const_match = re.findall(r'([+-]?\d+)(?!x)', expr)
                    
                        x_coef = 0
                        if x_match:
                            coef = x_match.group(1)
                            if coef in ['', '+']:
                                x_coef = 1
                            elif coef == '-':
                                x_coef = -1
                            else:
                                x_coef = int(coef)
                    
                        const = sum(int(c) for c in const_match) if const_match else 0
                        return (x_coef, const)
                
                    try:
                        user_norm = normalize_algebra(user_answer)
                        correct_norm = normalize_algebra(correct_answer)
                        return user_norm == correct_norm
                    except:
                        return user_answer.lower() == correct_answer.lower()
            
                else:
                    return user_answer.lower() == correct_answer.lower()
                
            except Exception as e:
                return user_answer.lower() == correct_answer.lower()
    
    # Validate answer
        is_correct = validate_answer(answer, question['correct_answer'], topic)
    
    # Log attempt
        attempt_data = {
            'student_id': student_id,
            'session_id': session_id,
            'question_id': question['question_id'],
            'topic': topic,
            'answer_given': answer,
            'correct_answer': question['correct_answer'],
            'is_correct': is_correct,
            'time_spent_seconds': time_spent,
            'hints_used': 0,
            'difficulty_level': question['difficulty'],
            'content_format': question.get('recommended_format', 'Text'),
            'attempt_number': st.session_state.attempt_number
            }
        db.log_attempt(attempt_data)
        db.update_session_stats(session_id, is_correct)
    
    # Update progress
        mastery = db.get_topic_mastery(student_id, topic)
        difficulty = ai_engine.recommend_difficulty(student_id, topic)
        format_pref = ai_engine.recommend_format(student_id)
        db.update_progress(student_id, topic, mastery, difficulty, format_pref)
    
    # Generate feedback
        if is_correct:
            is_fast = time_spent < 45
            feedback = feedback_generator.generate_correct_feedback(
                student_id, question, time_spent, is_fast)
            st.session_state.show_feedback = True
            st.session_state.feedback_data = feedback
        else:
            feedback = feedback_generator.generate_incorrect_feedback(
                student_id, question, answer, st.session_state.attempt_number)
        # Store correct answer and user answer for display
            feedback['correct_answer'] = question['correct_answer']
            feedback['user_answer'] = answer
            st.session_state.show_feedback = True
            st.session_state.feedback_data = feedback
            st.session_state.attempt_number += 1
    
    # Check for mastery
            if mastery >= 90:
                mastery_feedback = feedback_generator.generate_mastery_feedback(student_id, topic)
                if mastery_feedback:
                    display_feedback(mastery_feedback)
    
            st.rerun()


# ==================== PAGE: PROGRESS ====================

def page_progress():
    """Detailed progress and analytics page"""
    student_id = st.session_state.student_id
    stats = get_student_stats(student_id)
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("📊 Your Learning Progress")
    with col2:
        if st.button("🔙 Back to Quiz"):
            st.session_state.page = 'quiz'
            st.rerun()
    
    # Overall stats
    st.subheader("📈 Overall Performance")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Learner Type", stats['learner_type'])
    with col2:
        st.metric("Total Questions", stats['total_questions'])
    with col3:
        st.metric("Overall Accuracy", f"{stats['overall_accuracy']:.1f}%")
    with col4:
        st.metric("Avg. Time/Question", f"{stats['avg_time']:.0f}s")
    
    st.markdown("---")
    
    # Topic-wise breakdown
    st.subheader("📚 Performance by Topic")
    
    topic_data = []
    for topic_key, topic_name in config.TOPICS.items():
        attempts = db.get_topic_attempts(student_id, topic_key)
        if attempts:
            correct = sum(1 for a in attempts if a['is_correct'])
            total_time = sum(a['time_spent_seconds'] for a in attempts)
            
            topic_data.append({
                'Topic': topic_name,
                'Questions': len(attempts),
                'Correct': correct,
                'Accuracy': (correct / len(attempts)) * 100,
                'Avg Time': total_time / len(attempts),
                'Mastery': db.get_topic_mastery(student_id, topic_key)
            })
    
    if topic_data:
        df = pd.DataFrame(topic_data)
        st.dataframe(df, use_container_width=True)
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            fig1 = px.bar(df, x='Topic', y='Mastery', 
                         title='Mastery Level by Topic',
                         color='Mastery',
                         color_continuous_scale='Greens')
            fig1.update_layout(yaxis_range=[0, 100])
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            fig2 = px.line(df, x='Topic', y='Avg Time',
                          title='Average Time per Topic',
                          markers=True)
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No data available yet. Start practicing!")
    
    # Recent activity
    st.subheader("🕐 Recent Activity")
    
    recent_attempts = db.get_recent_attempts(student_id, limit=10)
    
    if recent_attempts:
        recent_df = pd.DataFrame([{
            'Question': a['question_id'],
            'Topic': a['topic'].title(),
            'Result': '✅' if a['is_correct'] else '❌',
            'Time': f"{a['time_spent_seconds']}s",
            'Difficulty': a['difficulty_level'],
            'Timestamp': a['timestamp'].strftime('%Y-%m-%d %H:%M')
        } for a in recent_attempts])
        
        st.dataframe(recent_df, use_container_width=True)
    else:
        st.info("No recent activity")
    
    # Insights
    st.subheader("💡 AI Insights & Recommendations")
    
    insights = ai_engine.get_learner_insights(student_id)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🎯 Recommended Next Steps:**")
        for rec in insights['recommendations']:
            st.info(f"• {rec}")
    
    with col2:
        st.markdown("**📊 Your Learning Profile:**")
        st.write(f"**Type:** {insights['learner_type']}")
        st.write(f"**Overall Accuracy:** {insights['overall_accuracy']:.1%}")
        st.write(f"**Avg. Hints Used:** {insights['avg_hints_used']:.1f}")

# ==================== MAIN APP ====================

def main():
    """Main application logic"""
    
    # Sidebar
    with st.sidebar:
        st.image("https://via.placeholder.com/150x50?text=Math+Tutor", use_container_width=True)
        st.markdown("---")
        
        if st.session_state.student_id:
            student = db.get_student(st.session_state.student_id)
            st.write(f"**Logged in as:**")
            st.write(f"{student['name']}")
            st.write(f"Type: {student.get('learner_type', 'Unknown')}")
            
            st.markdown("---")
            
            # Navigation
            st.subheader("📍 Navigation")
            
            if st.button("🏠 Dashboard", use_container_width=True):
                st.session_state.page = 'dashboard'
                st.rerun()
            
            if st.session_state.current_topic:
                if st.button("📝 Continue Quiz", use_container_width=True):
                    st.session_state.page = 'quiz'
                    st.rerun()
            
            if st.button("📊 My Progress", use_container_width=True):
                st.session_state.page = 'progress'
                st.rerun()
            
            st.markdown("---")
            
            # Quick stats
            st.subheader("📈 Quick Stats")
            stats = get_student_stats(st.session_state.student_id)
            st.metric("Questions", stats['total_questions'])
            st.metric("Accuracy", f"{stats['overall_accuracy']:.0f}%")
        
        else:
            st.info("Please login to continue")
        
        st.markdown("---")
        st.caption("Adaptive Math Tutor v1.0")
        st.caption("Powered by AI")
    
    # Main content routing
    if st.session_state.page == 'login':
        page_login()
    elif st.session_state.page == 'dashboard':
        page_dashboard()
    elif st.session_state.page == 'quiz':
        page_quiz()
    elif st.session_state.page == 'progress':
        page_progress()

if __name__ == "__main__":
    main()
