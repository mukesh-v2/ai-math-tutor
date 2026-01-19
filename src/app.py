# src/app.py
"""
Production-Ready Adaptive Math Tutor - WITH GAMIFICATION & LEADERBOARD
Complete Priority 2 Integration
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
import re
import random

from database import db
from ai_engine import ai_engine
from content_selector import content_selector
from feedback_generator import feedback_generator
from question_bank import question_bank
from gamification import gamification
from leaderboard import leaderboard_engine
import config
from question_bank import question_bank

# ============================================
# PAGE CONFIGURATION
# ============================================
st.set_page_config(
    page_title="Adaptive Math Tutor",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CUSTOM CSS - ENHANCED WITH GAMIFICATION
# ============================================
def add_custom_css():
    st.markdown("""
    <style>
    /* ==================== BASE STYLES ==================== */
    .stMarkdown, .stText, p, span, div, h1, h2, h3, h4, h5, h6, label {
        color: #262730 !important;
    }
    
    /* ==================== RADIO BUTTONS - FIXED ==================== */
    .stRadio > label {
        color: #262730 !important;
        font-weight: 600;
        font-size: 16px;
    }
    
    .stRadio > div {
        color: #262730 !important;
    }
    
    /* Fix the radio button labels */
    .stRadio [role="radiogroup"] label {
        background: #f8f9fa !important;
        padding: 15px 20px !important;
        border-radius: 8px !important;
        margin: 8px 0 !important;
        border: 2px solid #e0e0e0 !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        display: flex !important;
        align-items: center !important;
        gap: 12px !important;
    }
    
    /* Make the text visible */
    .stRadio [role="radiogroup"] label > div:last-child {
        color: #1a1a1a !important;
        font-size: 16px !important;
        font-weight: 500 !important;
        flex: 1 !important;
    }
    
    /* Style the radio circle */
    .stRadio [role="radiogroup"] label > div:first-child {
        flex-shrink: 0 !important;
    }
    
    /* Hover effect */
    .stRadio [role="radiogroup"] label:hover {
        background: #e3f2fd !important;
        border-color: #2196F3 !important;
        transform: translateX(5px) !important;
    }
    
    /* Selected state */
    .stRadio [role="radiogroup"] label[data-checked="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border-color: #667eea !important;
    }
    
    .stRadio [role="radiogroup"] label[data-checked="true"] > div:last-child {
        color: white !important;
        font-weight: 600 !important;
    }
    
    /* ==================== QUESTION CARD ==================== */
    .question-card {
        background: white;
        padding: 30px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin: 20px 0;
        color: #262730 !important;
    }
    
    .question-text {
        font-size: 24px;
        font-weight: 600;
        color: #1a1a1a !important;
        margin-bottom: 20px;
    }
    
    /* ==================== BUTTONS ==================== */
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        font-weight: 600;
        padding: 12px 30px;
        border-radius: 8px;
        border: none;
        font-size: 16px;
        transition: all 0.3s;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    
    /* ==================== METRICS ==================== */
    [data-testid="stMetricValue"] {
        color: #1a1a1a !important;
        font-size: 32px !important;
        font-weight: 700 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #666 !important;
    }
    
    /* ==================== SIDEBAR ==================== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        min-width: 250px !important;
    }
    
    section[data-testid="stSidebar"] > div {
        background: transparent;
    }
    
    section[data-testid="stSidebar"] * {
        color: white !important;
    }
    
    section[data-testid="stSidebar"] button {
        background: rgba(255,255,255,0.2) !important;
        border: 2px solid rgba(255,255,255,0.3) !important;
        color: white !important;
    }
    
    section[data-testid="stSidebar"] button:hover {
        background: rgba(255,255,255,0.3) !important;
        border-color: white !important;
    }
    
    /* ==================== MOBILE RESPONSIVENESS ==================== */
    @media only screen and (max-width: 768px) {
        .stRadio [role="radiogroup"] label {
            padding: 12px 15px !important;
            font-size: 14px !important;
        }
        
        .question-card {
            padding: 15px !important;
        }
        
        .question-text {
            font-size: 18px !important;
        }
    }
    
    /* ==================== XP BAR ==================== */
    .xp-bar-container {
        background: rgba(255,255,255,0.2);
        border-radius: 10px;
        height: 25px;
        margin: 10px 0;
        overflow: hidden;
    }
    
    .xp-bar-fill {
        background: linear-gradient(90deg, #ffd700 0%, #ffed4e 100%);
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #000 !important;
        font-weight: 700;
        font-size: 12px;
    }
    
    /* ==================== BADGES ==================== */
    .badge-container {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin: 10px 0;
    }
    
    .badge {
        background: rgba(255,255,255,0.2);
        padding: 8px 12px;
        border-radius: 20px;
        font-size: 20px;
        border: 2px solid rgba(255,255,255,0.3);
    }
    
    .badge-new {
        animation: pulse 1s infinite;
        border-color: gold !important;
        background: rgba(255,215,0,0.3) !important;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.1); }
    }
    
    /* ==================== TIMER ==================== */
    .timer {
        font-size: 18px;
        font-weight: 600;
        color: #ff6b6b !important;
        padding: 10px;
        background: #fff3f3;
        border-radius: 8px;
        text-align: center;
        margin: 10px 0;
    }
    
    /* ==================== HINT BOX ==================== */
    .hint-box {
        background: #fff9e6;
        border-left: 4px solid #ffc107;
        padding: 15px;
        border-radius: 8px;
        margin: 15px 0;
        color: #856404 !important;
    }
    
    /* ==================== PROGRESS BAR ==================== */
    .progress-container {
        background: #e0e0e0;
        border-radius: 10px;
        height: 20px;
        margin: 15px 0;
        overflow: hidden;
    }
    
    .progress-bar {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease;
        color: white;
        text-align: center;
        line-height: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    
    /* ==================== DIFFICULTY BADGES ==================== */
    .difficulty-badge {
        display: inline-block;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: 600;
        color: white !important;
        margin: 10px 0;
    }
    
    .diff-beginner { background: #4caf50; }
    .diff-intermediate { background: #ff9800; }
    .diff-advanced { background: #f44336; }
    
    /* ==================== SESSION COMPLETE ==================== */
    .session-complete {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        padding: 30px;
        border-radius: 15px;
        text-align: center;
        margin: 20px 0;
    }
    
    .session-complete h2 {
        color: white !important;
    }
    
    /* ==================== LEADERBOARD ==================== */
    .leaderboard-row {
        background: white;
        padding: 15px;
        margin: 10px 0;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        display: flex;
        align-items: center;
        gap: 15px;
    }
    
    .rank-badge {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 18px;
        color: white !important;
    }
    
    .rank-1 { background: linear-gradient(135deg, #ffd700 0%, #ffed4e 100%); color: #000 !important; }
    .rank-2 { background: linear-gradient(135deg, #c0c0c0 0%, #e8e8e8 100%); color: #000 !important; }
    .rank-3 { background: linear-gradient(135deg, #cd7f32 0%, #e5a76e 100%); color: #fff !important; }
    .rank-other { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
    
    /* ==================== EXPANDER ==================== */
    .streamlit-expanderHeader {
        background: #f8f9fa;
        border-radius: 8px;
        font-weight: 600;
    }
    
    /* ==================== TABS ==================== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: #f8f9fa;
        border-radius: 8px 8px 0 0;
        padding: 10px 20px;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
    }
    
    /* ==================== DOWNLOAD BUTTON ==================== */
    .stDownloadButton button {
        background: linear-gradient(135deg, #4caf50 0%, #45a049 100%) !important;
    }
    
    /* ==================== SELECTBOX ==================== */
    .stSelectbox {
        color: #262730 !important;
    }
    </style>
    """, unsafe_allow_html=True)


add_custom_css()

# ============================================
# SESSION STATE INITIALIZATION
# ============================================
def init_session_state():
    defaults = {
        'student_id': None,
        'session_id': None,
        'current_topic': None,
        'current_question': None,
        'question_start_time': None,
        'selected_answer': None,
        'show_feedback': False,
        'feedback_data': None,
        'questions_in_session': 0,
        'correct_in_session': 0,
        'page': 'landing',
        'asked_questions': [],
        'show_hint': False,
        'hints_used_current': 0,
        'session_complete': False,
        'max_questions_per_session': 10,
        'new_badges': [],  # NEW: Track newly earned badges
        'session_xp_earned': 0  # NEW: Track XP earned in session
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

def page_teacher_view():
    """Production Teacher Dashboard with Multi-Student Access"""
    
    # Check if logged in user is a teacher
    if 'student_id' not in st.session_state or not st.session_state.student_id:
        st.error("Please log in first")
        st.session_state.page = 'landing'
        st.rerun()
        return
    
    # Get teacher info
    teacher = db.get_student(st.session_state.student_id)
    if not teacher:
        st.error("User not found")
        return
    
    # Verify teacher status
    is_teacher = db.is_teacher(teacher['email'])
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("👩‍🏫 Teacher Dashboard")
    with col2:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.student_id = None
            st.session_state.page = 'landing'
            st.rerun()
    
    # Show demo mode warning if not a teacher
    if not is_teacher:
        st.info("""
        ⚠️ **Demo Mode:** Showing your account as example. 
        In production, teachers would have access to multiple students.
        
        To enable teacher mode, add your email to the TEACHER_EMAILS environment variable.
        """)
        st.markdown("---")
    
    # Get class statistics
    class_stats = db.get_class_stats()
    
    # Class Overview Section
    st.markdown("## 📊 Class Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Students",
            class_stats['total_students'],
            help="Number of registered students"
        )
    
    with col2:
        st.metric(
            "Total Questions",
            class_stats['total_questions'],
            help="Questions attempted by all students"
        )
    
    with col3:
        st.metric(
            "Avg Accuracy",
            f"{class_stats['avg_accuracy']}%",
            help="Average accuracy across all students"
        )
    
    with col4:
        st.metric(
            "Avg XP",
            int(class_stats['avg_xp']),
            help="Average XP earned by students"
        )
    
    st.markdown("---")
    
    # Performance Highlights
    st.markdown("## 🌟 Performance Highlights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Top Performer")
        top_performers = db.get_top_performers(limit=1)
        if top_performers:
            top = top_performers[0]
            st.success(f"**{top['name']}**")
            st.caption(f"✨ {top.get('total_xp', 0)} XP | 📈 {top.get('overall_accuracy', 0)*100:.1f}% Accuracy")
        else:
            st.info("No students yet")
    
    with col2:
        st.markdown("### Most Improved")
        improved = db.get_most_improved(limit=1)
        if improved:
            imp = improved[0]
            st.info(f"**{imp['name']}**")
            st.caption(f"📊 {imp.get('total_questions', 0)} Questions | 🎯 {imp.get('overall_accuracy', 0)*100:.1f}% Accuracy")
        else:
            st.info("No students yet")
    
    st.markdown("---")
    
    # Learner Type Distribution
    st.markdown("## 📈 Learner Type Distribution")
    
    distribution = db.get_learner_type_distribution()
    
    if sum(distribution.values()) > 0:
        # Create pie chart
        fig = go.Figure(data=[go.Pie(
            labels=list(distribution.keys()),
            values=list(distribution.values()),
            hole=0.4,
            marker=dict(colors=['#ff6b6b', '#4ecdc4', '#45b7d1'])
        )])
        
        fig.update_layout(
            title="Student Distribution by Learner Type",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Table view
        st.markdown("### Student Distribution by Learner Type")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("🔴 Struggling", distribution.get('Struggling', 0))
        with col2:
            st.metric("🟡 Average", distribution.get('Average', 0))
        with col3:
            st.metric("🟢 Advanced", distribution.get('Advanced', 0))
    else:
        st.info("No student data available yet")
    
    st.markdown("---")
    
    # Individual Student Performance
    st.markdown("## 👥 Individual Student Performance")
    
    # Get all students
    all_students = db.get_all_students()
    
    if all_students:
        # Create student table
        student_data = []
        
        for student in all_students:
            student_id = student['student_id']
            
            # Get performance metrics
            metrics = db.get_performance_metrics(student_id)
            
            # Classify learner
            from ai_engine import ai_engine
            learner_type = ai_engine.classify_learner(student_id) if metrics['total_attempts'] >= 3 else 'N/A'
            
            student_data.append({
                'Name': student['name'],
                'Email': student['email'],
                'Grade': student.get('grade', 'N/A'),
                'Learner Type': learner_type,
                'Questions': student.get('total_questions', 0),
                'Accuracy': f"{student.get('overall_accuracy', 0)*100:.1f}%",
                'XP': student.get('total_xp', 0),
                'Level': gamification.get_level(student.get('total_xp', 0)) if 'gamification' in dir() else 1,
                'Badges': len(student.get('badges', []))
            })
        
        # Create DataFrame
        df = pd.DataFrame(student_data)
        
        # Display table
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Name": st.column_config.TextColumn("Student Name", width="medium"),
                "Email": st.column_config.TextColumn("Email", width="medium"),
                "Grade": st.column_config.NumberColumn("Grade", format="%d"),
                "Learner Type": st.column_config.TextColumn("Type", width="small"),
                "Questions": st.column_config.NumberColumn("Questions", format="%d"),
                "Accuracy": st.column_config.TextColumn("Accuracy"),
                "XP": st.column_config.NumberColumn("XP", format="%d"),
                "Level": st.column_config.NumberColumn("Level", format="%d"),
                "Badges": st.column_config.NumberColumn("Badges", format="%d")
            }
        )
        
        # Download report button
        st.markdown("---")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.markdown("### 📥 Export Reports")
        
        with col2:
            # CSV export
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"class_report_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col3:
            # Excel export
            from io import BytesIO
            
            output = BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                df.to_excel(writer, index=False, sheet_name='Class Report')
            
            st.download_button(
                label="Download Excel",
                data=output.getvalue(),
                file_name=f"class_report_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        
    else:
        st.info("No students registered yet")
    
    st.markdown("---")
    
    # Topic Performance Analysis
    st.markdown("## 📚 Topic Performance Analysis")
    
    if all_students:
        topic_performance = []
        
        for topic_key, topic_name in config.TOPICS.items():
            topic_attempts = []
            topic_correct = []
            
            for student in all_students:
                student_id = student['student_id']
                attempts = db.get_topic_attempts(student_id, topic_key)
                
                if attempts:
                    topic_attempts.extend(attempts)
                    topic_correct.extend([1 for a in attempts if a.get('is_correct')])
            
            if topic_attempts:
                accuracy = (sum(topic_correct) / len(topic_attempts)) * 100
                topic_performance.append({
                    'Topic': topic_name,
                    'Total Attempts': len(topic_attempts),
                    'Accuracy': accuracy
                })
        
        if topic_performance:
            topic_df = pd.DataFrame(topic_performance)
            
            # Bar chart
            fig = px.bar(
                topic_df,
                x='Topic',
                y='Accuracy',
                title='Class Performance by Topic',
                color='Accuracy',
                color_continuous_scale='RdYlGn',
                range_color=[0, 100]
            )
            
            fig.update_layout(yaxis_range=[0, 100], height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            # Table
            st.dataframe(topic_df, use_container_width=True, hide_index=True)
        else:
            st.info("No topic performance data available yet")
    
    st.markdown("---")
    
    # Recent Activity
    st.markdown("## 🕐 Recent Activity")
    
    if all_students:
        all_recent = []
        
        for student in all_students[:10]:  # Limit to 10 students for performance
            student_id = student['student_id']
            attempts = db.get_recent_attempts(student_id, limit=5)
            
            for attempt in attempts:
                all_recent.append({
                    'Student': student['name'],
                    'Topic': attempt.get('topic', 'Unknown').title(),
                    'Question ID': attempt.get('question_id', 'N/A'),
                    'Result': '✅' if attempt.get('is_correct') else '❌',
                    'Time': f"{attempt.get('time_spent_seconds', 0)}s",
                    'Timestamp': datetime.fromisoformat(attempt['timestamp']).strftime('%Y-%m-%d %H:%M')
                })
        
        if all_recent:
            # Sort by timestamp
            all_recent.sort(key=lambda x: x['Timestamp'], reverse=True)
            
            recent_df = pd.DataFrame(all_recent[:20])  # Show last 20 activities
            st.dataframe(recent_df, use_container_width=True, hide_index=True)
        else:
            st.info("No recent activity")
    
    st.markdown("---")
    
    # Footer
    st.caption(f"Teacher Dashboard • Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# ============================================
# SHARED SIDEBAR - WITH GAMIFICATION
# ============================================
def render_sidebar():
    """Render sidebar navigation with ALL pages"""
    with st.sidebar:
        st.markdown("### 🧮 Adaptive Math Tutor")
        st.markdown("---")
        
        if st.session_state.student_id:
            student = db.get_student(st.session_state.student_id)

            is_teacher = db.is_teacher(student['email'])

            if not student:
                st.error("Session expired")
                if st.button("Login Again", use_container_width=True):
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()
                return
            
            if student:
                st.markdown(f"### 👤 {student['name']}")
                
                # Level and XP Display
                total_xp = student.get('total_xp', 0)
                current_level = gamification.get_level(total_xp)
                next_level_xp = gamification.get_xp_for_next_level(current_level)
                current_level_xp = (current_level - 1) ** 2 * 100
                xp_progress = ((total_xp - current_level_xp) / (next_level_xp - current_level_xp)) * 100 if (next_level_xp - current_level_xp) > 0 else 0
                
                st.markdown(f"**Level {current_level}** ⭐")
                st.markdown(f"**{total_xp} XP** | Next: {next_level_xp} XP")
                
                # XP Progress Bar
                st.markdown(f"""
                <div class="xp-bar-container">
                    <div class="xp-bar-fill" style="width: {xp_progress}%">
                        {xp_progress:.0f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Badges Display
                badges = student.get('badges', [])
                if badges:
                    st.markdown("**🏆 Badges**")
                    badge_html = '<div class="badge-container">'
                    for badge_id in badges[:5]:
                        badge_info = gamification.badges.get(badge_id, {})
                        badge_emoji = badge_info.get('name', '🏆').split()[0]
                        badge_html += f'<span class="badge" title="{badge_info.get("description", "")}">{badge_emoji}</span>'
                    if len(badges) > 5:
                        badge_html += f'<span class="badge">+{len(badges) - 5}</span>'
                    badge_html += '</div>'
                    st.markdown(badge_html, unsafe_allow_html=True)
                
                st.markdown(f"**Type:** {student.get('learner_type', 'Average')}")
                
                # Show session stats if in quiz
                if st.session_state.page == 'quiz' and not st.session_state.session_complete:
                    st.markdown("---")
                    st.markdown("### 📊 Current Session")
                    
                    progress = (st.session_state.questions_in_session / 
                               st.session_state.max_questions_per_session) * 100
                    
                    st.markdown(f"""
                    <div class="progress-container">
                        <div class="progress-bar" style="width: {progress}%">
                            {st.session_state.questions_in_session}/{st.session_state.max_questions_per_session}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.session_state.questions_in_session > 0:
                        accuracy = (st.session_state.correct_in_session / 
                                   st.session_state.questions_in_session * 100)
                        st.metric("Session Accuracy", f"{accuracy:.1f}%")
                    
                    st.metric("XP Earned", st.session_state.session_xp_earned)
                
                st.markdown("---")
                st.markdown("### 📍 Navigation")
                
                if st.button("🏠 Dashboard", use_container_width=True):
                    st.session_state.page = 'dashboard'
                    st.rerun()
                
                if st.button("📝 Practice", use_container_width=True):
                    st.session_state.page = 'dashboard'
                    st.rerun()
                
                if st.button("📈 Progress", use_container_width=True):
                    st.session_state.page = 'progress'
                    st.rerun()
                
                if st.button("🤖 AI Insights", use_container_width=True):
                    st.session_state.page = 'ai_insights'
                    st.rerun()
                
                if st.button("🏆 Leaderboard", use_container_width=True):
                    st.session_state.page = 'leaderboard'
                    st.rerun()
                
                if st.button("🎖️ My Badges", use_container_width=True):
                    st.session_state.page = 'badges'
                    st.rerun()
                
                # NEW PRIORITY 3 BUTTONS
                st.markdown("---")
                st.markdown("### 🚀 Advanced")
                
                if st.button("📄 Progress Report", use_container_width=True):
                    st.session_state.page = 'progress_report'
                    st.rerun()
                
                if st.button("📅 Study Plan", use_container_width=True):
                    st.session_state.page = 'study_plan'
                    st.rerun()
                
                if st.button("👨‍🏫 Teacher View", use_container_width=True):
                    st.session_state.page = 'teacher_dashboard'
                    st.rerun()
                
                st.markdown("---")
                
                if st.button("🚪 Logout", use_container_width=True):
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()
        else:
            st.markdown("### Welcome!")
            st.markdown("Please login to continue")

# ============================================
# PAGE: PROGRESS REPORT (NEW - PRIORITY 3)
# ============================================
def page_progress_report():
    render_sidebar()
    
    st.title("📄 Progress Report")
    
    student = db.get_student(st.session_state.student_id)
    
    if not student:
        st.error("Student not found")
        return
    
    # Check if student has enough data
    if student.get('total_questions', 0) < 5:
        st.warning("⚠️ Complete at least 5 questions to generate a comprehensive report.")
        if st.button("Start Practice Now"):
            st.session_state.page = 'dashboard'
            st.rerun()
        return
    
    st.write("Generate a comprehensive progress report with detailed analytics and recommendations.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 Generate Full Report", use_container_width=True, type="primary"):
            with st.spinner("Generating comprehensive report..."):
                from report_generator import report_generator
                report = report_generator.generate_progress_report(st.session_state.student_id)
                
                if report:
                    st.session_state.current_report = report
                    st.success("✅ Report generated successfully!")
                else:
                    st.error("Failed to generate report")
    
    with col2:
        if st.button("📋 Quick Summary", use_container_width=True):
            with st.spinner("Generating summary..."):
                from report_generator import report_generator
                summary = report_generator.generate_summary_report(st.session_state.student_id)
                st.session_state.current_summary = summary
    
    # Display report if generated
    if hasattr(st.session_state, 'current_report') and st.session_state.current_report:
        display_full_report(st.session_state.current_report)
    
    # Display summary if generated
    if hasattr(st.session_state, 'current_summary') and st.session_state.current_summary:
        display_quick_summary(st.session_state.current_summary)

def display_full_report(report):
    """Display comprehensive report"""
    st.markdown("---")
    st.subheader("📊 Comprehensive Progress Report")
    
    # Student Profile
    with st.expander("👤 Student Profile", expanded=True):
        profile = report['student_profile']
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Name", profile['name'])
            st.metric("Grade", profile['grade'])
        
        with col2:
            st.metric("Learner Type", profile['learner_type'])
            st.metric("Level", profile['level'])
        
        with col3:
            st.metric("Total XP", profile['total_xp'])
            st.metric("Badges", profile['badges_earned'])
    
    # Overall Performance
    with st.expander("📈 Overall Performance", expanded=True):
        perf = report['overall_performance']
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Questions", perf['total_questions'])
        
        with col2:
            st.metric("Correct", perf['total_correct'])
        
        with col3:
            st.metric("Accuracy", perf['overall_accuracy'])
        
        with col4:
            st.metric("Avg Time", perf['average_time_per_question'])
    
    # Topic Mastery
    with st.expander("🎯 Topic Mastery"):
        for topic, data in report['topic_mastery'].items():
            st.markdown(f"### {topic}")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Mastery", f"{data['mastery']:.1f}%")
            with col2:
                st.metric("Attempts", data['total_attempts'])
            with col3:
                st.metric("Accuracy", f"{data['accuracy']:.1f}%")
            
            st.progress(data['mastery'] / 100)
    
    # Learning Insights
    with st.expander("🧠 AI Learning Insights", expanded=True):
        insights = report['learning_insights']
        
        st.markdown(f"**Learning Style:** {insights['learning_style']}")
        
        st.markdown("**AI Recommendations:**")
        for i, rec in enumerate(insights['ai_recommendations'], 1):
            st.write(f"{i}. {rec}")
        
        st.info(f"**Next Focus:** {insights['next_focus']['skill']} - {insights['next_focus']['reason']}")
    
    # Study Plan Recommendation
    with st.expander("📅 Recommended Study Plan"):
        plan_rec = report['recommendations']['study_plan']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Duration:** {plan_rec['duration']}")
            st.markdown(f"**Focus:** {plan_rec['focus']}")
            st.markdown(f"**Daily Goal:** {plan_rec['daily_goal']}")
        
        with col2:
            st.markdown(f"**Difficulty Mix:** {plan_rec['difficulty_mix']}")
            st.markdown(f"**Strategy:** {plan_rec['strategy']}")
    
    # Download Options
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        import json
        report_json = json.dumps(report, indent=2)
        st.download_button(
            label="📥 Download JSON",
            data=report_json,
            file_name=f"report_{st.session_state.student_id}.json",
            mime="application/json",
            use_container_width=True
        )
    
    with col2:
        # Convert to CSV format (simplified)
        if st.button("📥 Export CSV", use_container_width=True):
            st.info("CSV export coming soon!")
    
    with col3:
        if st.button("✉️ Email Report", use_container_width=True):
            st.info("Email functionality coming soon!")

def display_quick_summary(summary):
    """Display quick summary"""
    st.markdown("---")
    st.subheader("📋 Quick Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Level", summary['level'])
        st.metric("Questions", summary['total_questions'])
    
    with col2:
        st.metric("Accuracy", summary['accuracy'])
        st.metric("Badges", summary['badges'])
    
    with col3:
        st.metric("Learner Type", summary['learner_type'])

# ============================================
# PAGE: STUDY PLAN (NEW - PRIORITY 3)
# ============================================
def page_study_plan():
    render_sidebar()
    
    st.title("📅 Personalized Study Plan")
    
    student = db.get_student(st.session_state.student_id)
    
    if not student:
        st.error("Student not found")
        return
    
    # Check if student has enough data
    if student.get('total_questions', 0) < 3:
        st.warning("⚠️ Complete at least 3 questions to generate a personalized study plan.")
        if st.button("Start Practice Now"):
            st.session_state.page = 'dashboard'
            st.rerun()
        return
    
    st.write("Get an AI-generated study plan tailored to your learning style and goals.")
    
    # Plan configuration
    col1, col2 = st.columns(2)
    
    with col1:
        duration = st.selectbox(
            "Plan Duration",
            options=[7, 10, 14, 21, 30],
            index=1,
            help="Select how many days you want to study"
        )
    
    with col2:
        if st.button("🎯 Generate Study Plan", use_container_width=True, type="primary"):
            with st.spinner("Creating your personalized study plan..."):
                from study_planner import study_planner
                plan = study_planner.generate_study_plan(st.session_state.student_id, duration)
                st.session_state.current_plan = plan
                st.success("✅ Study plan created!")
    
    # Display plan if generated
    if hasattr(st.session_state, 'current_plan') and st.session_state.current_plan:
        display_study_plan(st.session_state.current_plan)

def display_study_plan(plan):
    """Display the study plan"""
    st.markdown("---")
    
    # Plan Overview
    st.subheader("📋 Plan Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Duration", f"{plan['duration_days']} days")
    
    with col2:
        st.metric("Learner Type", plan['learner_type'])
    
    with col3:
        start_date = datetime.fromisoformat(plan['start_date']).strftime('%b %d')
        st.metric("Start", start_date)
    
    with col4:
        end_date = datetime.fromisoformat(plan['end_date']).strftime('%b %d')
        st.metric("End", end_date)
    
    # Focus Skills
    st.subheader("🎯 Focus Skills")
    
    for skill in plan['focus_skills']:
        with st.expander(f"{skill['skill'].title()} - {skill['priority'].upper()} Priority"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Current Mastery", f"{skill['current_mastery']:.1%}")
            
            with col2:
                st.metric("Target Mastery", f"{skill['target_mastery']:.1%}")
            
            progress = skill['current_mastery'] / skill['target_mastery'] * 100
            st.progress(min(progress, 100) / 100)
    
    # Daily Schedule
    st.subheader("📆 Daily Schedule")
    
    # Show first 7 days in detail
    for day_plan in plan['daily_schedule'][:7]:
        with st.expander(f"Day {day_plan['day']} - {day_plan['date']} - {day_plan['focus_skill'].title()}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Questions:** {day_plan['total_questions']}")
                st.markdown(f"**Estimated Time:** {day_plan['estimated_time']}")
            
            with col2:
                st.markdown("**Difficulty Mix:**")
                for diff, percent in day_plan['difficulty_distribution'].items():
                    st.write(f"• {diff}: {percent}%")
            
            st.markdown("**Daily Goals:**")
            for goal in day_plan['goals']:
                st.write(f"✓ {goal}")
    
    if len(plan['daily_schedule']) > 7:
        with st.expander(f"View Remaining {len(plan['daily_schedule']) - 7} Days"):
            for day_plan in plan['daily_schedule'][7:]:
                st.markdown(f"**Day {day_plan['day']}** ({day_plan['date']}): {day_plan['focus_skill'].title()} - {day_plan['total_questions']} questions")
    
    # Milestones
    st.subheader("🏆 Milestones")
    
    for milestone in plan['milestones']:
        st.info(f"**Day {milestone['day']}: {milestone['title']}**\n\n"
                f"• Criteria: {milestone['criteria']}\n\n"
                f"• Reward: {milestone['reward']}")
    
    # Success Criteria
    st.subheader("✅ Success Criteria")
    
    for i, criterion in enumerate(plan['success_criteria'], 1):
        st.write(f"{i}. {criterion}")
    
    # Action Button
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🚀 Start Plan", use_container_width=True, type="primary"):
            st.session_state.page = 'dashboard'
            st.success("Plan activated! Start practicing now.")
            st.rerun()
    
    with col2:
        # Download plan
        import json
        plan_json = json.dumps(plan, indent=2)
        st.download_button(
            label="📥 Download Plan",
            data=plan_json,
            file_name=f"study_plan_{st.session_state.student_id}.json",
            mime="application/json",
            use_container_width=True
        )
    
    with col3:
        if st.button("🔄 Generate New Plan", use_container_width=True):
            if 'current_plan' in st.session_state:
                del st.session_state.current_plan
            st.rerun()

# ============================================
# PAGE: TEACHER DASHBOARD (NEW - PRIORITY 3)
# ============================================
def page_teacher_dashboard():
    render_sidebar()
    
    st.title("👨‍🏫 Teacher Dashboard")
    
    st.info("🔐 **Demo Mode:** Showing your account as example. In production, teachers would have access to multiple students.")
    
    # In production, this would come from teacher's class roster
    # For demo, we'll show the current student
    student_ids = [st.session_state.student_id]
    
    from teacher_dashboard import teacher_dashboard
    
    # Get class overview
    overview = teacher_dashboard.get_class_overview(student_ids)
    
    # Class Statistics
    st.subheader("📊 Class Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Students", overview['total_students'])
    
    with col2:
        st.metric("Total Questions", overview['class_statistics']['total_questions_class'])
    
    with col3:
        st.metric("Avg Accuracy", overview['class_statistics']['average_accuracy'])
    
    with col4:
        st.metric("Avg XP", overview['class_statistics']['average_xp'])
    
    # Top Performers
    st.subheader("🌟 Performance Highlights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success(f"**Top Performer:** {overview['class_statistics']['top_performer']}")
    
    with col2:
        st.info(f"**Most Improved:** {overview['class_statistics']['most_improved']}")
    
    # Learner Type Distribution
    st.subheader("📈 Learner Type Distribution")
    
    learner_dist = overview['class_statistics']['learner_distribution']
    
    if learner_dist:
        import plotly.express as px
        
        df_dist = pd.DataFrame([
            {'Type': k, 'Count': v} for k, v in learner_dist.items()
        ])
        
        fig = px.pie(df_dist, values='Count', names='Type', 
                     title='Student Distribution by Learner Type')
        st.plotly_chart(fig, use_container_width=True)
    
    # Alerts
    if overview['alerts']:
        st.subheader("⚠️ Alerts & Notifications")
        
        for alert in overview['alerts']:
            if alert['type'] == 'warning':
                st.warning(f"**{alert['student']}:** {alert['message']}")
            elif alert['type'] == 'success':
                st.success(f"**{alert['student']}:** {alert['message']}")
            else:
                st.info(f"**{alert['student']}:** {alert['message']}")
    
    # Student List
    st.subheader("👥 Student List")
    
    students_df = pd.DataFrame(overview['students'])
    
    if not students_df.empty:
        # Format for display
        display_cols = ['name', 'level', 'total_questions', 'accuracy', 'learner_type', 'badges', 'last_active']
        display_df = students_df[display_cols].copy()
        display_df.columns = ['Name', 'Level', 'Questions', 'Accuracy', 'Type', 'Badges', 'Last Active']
        display_df['Accuracy'] = display_df['Accuracy'].apply(lambda x: f"{x:.1f}%")
        
        st.dataframe(display_df, use_container_width=True)
    
    # Detailed Reports
    st.subheader("📄 Detailed Reports")
    
    selected_student = st.selectbox(
        "Select student for detailed report",
        options=[s['name'] for s in overview['students']],
        key="teacher_student_select"
    )
    
    if st.button("View Detailed Report", use_container_width=True):
        # Find student ID
        student_data = next(s for s in overview['students'] if s['name'] == selected_student)
        detailed = teacher_dashboard.get_student_detailed_report(student_data['student_id'])
        
        st.markdown("---")
        st.subheader(f"Report for {selected_student}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Profile**")
            st.write(f"Type: {detailed['student_profile']['learner_type']}")
            st.write(f"Level: {detailed['student_profile']['level']}")
        
        with col2:
            st.markdown("**Performance**")
            st.write(f"Questions: {detailed['performance']['total_questions']}")
            st.write(f"Accuracy: {detailed['performance']['accuracy']}")
        
        if detailed['performance']['strengths']:
            st.success("**Strengths:**")
            for s in detailed['performance']['strengths']:
                st.write(f"• {s['skill']}: {s['mastery']:.1%}")
        
        if detailed['performance']['areas_to_improve']:
            st.warning("**Areas to Improve:**")
            for a in detailed['performance']['areas_to_improve']:
                st.write(f"• {a['skill']}: {a['mastery']:.1%}")
        
        st.markdown("**Recommendations:**")
        for rec in detailed['recommendations']:
            st.write(f"• {rec}")

# ============================================
# HELPER FUNCTIONS
# ============================================
def calculate_time_spent():
    if st.session_state.question_start_time:
        return int((datetime.now() - st.session_state.question_start_time).total_seconds())
    return 0

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def get_unique_question(topic, difficulty):
    """Get a question that hasn't been asked in this session"""
    max_attempts = 50
    attempts = 0
    
    while attempts < max_attempts:
        question = question_bank.get_question(topic, difficulty)
        
        if question and question['question_id'] not in st.session_state.asked_questions:
            return question
        
        attempts += 1
    
    # If all questions asked, clear history and start over
    st.session_state.asked_questions = []
    return question_bank.get_question(topic, difficulty)

# ============================================
# PAGE: LANDING
# ============================================
def page_landing():
    render_sidebar()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<h1 style='text-align: center; color: #667eea;'>🧮 Adaptive Math Tutor</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; font-size: 18px; color: #666;'>Master mathematics at your own pace with AI-powered personalized learning</p>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        tab1, tab2 = st.tabs(["🔐 Login", "✨ Register"])
        
        with tab1:
            st.subheader("Welcome Back!")
            login_email = st.text_input("Email", key="login_email")
            
            if st.button("Login", key="login_btn", use_container_width=True):
                if login_email:
                    student = None
                    
                    if db.use_mongodb:
                        student = db.students.find_one({'email': login_email})
                    else:
                        for s in db.students_data:
                            if s.get('email') == login_email:
                                student = s
                                break
                    
                    if student:
                        st.session_state.student_id = student['student_id']
                        st.session_state.page = 'dashboard'
                        st.success(f"Welcome back, {student['name']}!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Email not found. Please register first.")
                else:
                    st.warning("Please enter your email")
        
        with tab2:
            st.subheader("Create Your Account")
            reg_name = st.text_input("Full Name", key="reg_name")
            reg_email = st.text_input("Email", key="reg_email")
            reg_grade = st.selectbox("Grade", options=[6, 7, 8, 9, 10], index=2, key="reg_grade")
            
            if st.button("Register", key="register_btn", use_container_width=True):
                if reg_name and reg_email:
                    if not validate_email(reg_email):
                        st.error("Please enter a valid email")
                    else:
                        student_id = f"STU{int(time.time())}"
                        db.create_student(student_id, reg_name, reg_email, reg_grade)
                        st.session_state.student_id = student_id
                        st.session_state.page = 'dashboard'
                        st.success(f"Welcome, {reg_name}! Account created successfully!")
                        st.balloons()
                        time.sleep(1)
                        st.rerun()
                else:
                    st.warning("Please fill in all fields")

# ============================================
# PAGE: DASHBOARD
# ============================================
def page_dashboard():
    render_sidebar()
    
    student = db.get_student(st.session_state.student_id)
    
    if not student:
        st.error("Student not found")
        st.session_state.page = 'landing'
        st.rerun()
        return
    
    st.title("🎯 Your Learning Dashboard")
    
    # Stats with XP
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Questions", student.get('total_questions', 0))
    
    with col2:
        st.metric("Correct", student.get('total_correct', 0))
    
    with col3:
        accuracy = student.get('overall_accuracy', 0) * 100
        st.metric("Accuracy", f"{accuracy:.1f}%")
    
    with col4:
        level = gamification.get_level(student.get('total_xp', 0))
        st.metric("Level", level)
    
    with col5:
        st.metric("Total XP", student.get('total_xp', 0))
    
    st.markdown("---")
    
    # Topic selection
    st.subheader("📚 Choose a Topic to Practice")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🔢 Fractions")
        mastery_frac = db.get_topic_mastery(st.session_state.student_id, 'fractions')
        st.progress(mastery_frac / 100)
        st.markdown(f"**Mastery:** {mastery_frac:.1f}%")
        
        if st.button("Start Practice", use_container_width=True, key="topic_fractions"):
            start_new_session('fractions')
    
    with col2:
        st.markdown("### 📐 Algebra")
        mastery_alg = db.get_topic_mastery(st.session_state.student_id, 'algebra')
        st.progress(mastery_alg / 100)
        st.markdown(f"**Mastery:** {mastery_alg:.1f}%")
        
        if st.button("Start Practice", use_container_width=True, key="topic_algebra"):
            start_new_session('algebra')
    
    with col3:
        st.markdown("### 🔷 Geometry")
        st.markdown("*Coming Soon!*")
        st.button("Start Practice", use_container_width=True, key="topic_geometry", disabled=True)

def start_new_session(topic):
    """Initialize a new practice session"""
    st.session_state.current_topic = topic
    st.session_state.page = 'quiz'
    st.session_state.session_id = f"SESSION_{int(time.time())}"
    st.session_state.questions_in_session = 0
    st.session_state.correct_in_session = 0
    st.session_state.asked_questions = []
    st.session_state.current_question = None
    st.session_state.show_hint = False
    st.session_state.hints_used_current = 0
    st.session_state.session_complete = False
    st.session_state.session_xp_earned = 0
    st.session_state.new_badges = []
    st.rerun()

# ============================================
# PAGE: QUIZ (WITH GAMIFICATION)
# ============================================
def page_quiz():
    render_sidebar()
    
    student = db.get_student(st.session_state.student_id)
    
    if not student:
        st.error("Student not found")
        return
    
    # Check if session complete
    if st.session_state.questions_in_session >= st.session_state.max_questions_per_session:
        st.session_state.session_complete = True
    
    if st.session_state.session_complete:
        show_session_complete()
        return
    
    # Get current question or load new one
    if not st.session_state.current_question:
        load_next_question()
    
    question = st.session_state.current_question
    
    if not question:
        st.error("No questions available for this topic")
        return
    
    # Display question
    st.markdown(f"<div class='question-card'>", unsafe_allow_html=True)
    st.markdown(f"<div class='question-text'>Question {st.session_state.questions_in_session + 1} of {st.session_state.max_questions_per_session}</div>", unsafe_allow_html=True)
    
    # Difficulty badge
    diff_class = f"diff-{question['difficulty'].lower()}"
    st.markdown(f"<span class='difficulty-badge {diff_class}'>{question['difficulty']}</span>", unsafe_allow_html=True)
    
    # Question text
    st.markdown(f"### {question['question_text']}")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Timer
    time_elapsed = calculate_time_spent()
    st.markdown(f"<div class='timer'>⏱️ Time: {time_elapsed} seconds</div>", unsafe_allow_html=True)
    
    # Auto-show hint logic
    learner_type = ai_engine.classify_learner(st.session_state.student_id)
    should_show_hint = ai_engine.should_show_hint(
        st.session_state.student_id,
        time_elapsed,
        question['difficulty']
    )
    
    # Hint section
    if not st.session_state.show_feedback:
        col_hint1, col_hint2 = st.columns([3, 1])
        
        with col_hint2:
            if st.button("💡 Show Hint", use_container_width=True):
                st.session_state.show_hint = True
                st.session_state.hints_used_current += 1
                st.rerun()
        
        if st.session_state.show_hint or should_show_hint:
            if not st.session_state.show_hint:
                st.session_state.show_hint = True
                st.session_state.hints_used_current += 1
            
            st.markdown(f"""
            <div class='hint-box'>
                <strong>💡 Hint:</strong><br>
                {question.get('hint_text', 'Break the problem into smaller steps.')}
            </div>
            """, unsafe_allow_html=True)
    
    # Answer options
    st.markdown("### Select your answer:")
    
    answer = st.radio(
        "Options:",
        options=question['options'],
        key=f"answer_radio_{st.session_state.questions_in_session}",
        label_visibility="collapsed"
    )
    
    # Submit button
    if not st.session_state.show_feedback:
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            if st.button("✅ Submit Answer", use_container_width=True, type="primary"):
                if answer:
                    process_answer(answer)
                else:
                    st.warning("Please select an answer")
    
    # Show feedback if available
    if st.session_state.show_feedback and st.session_state.feedback_data:
        display_feedback()

def load_next_question():
    """Load next unique question"""
    difficulty = ai_engine.recommend_difficulty(
        st.session_state.student_id,
        st.session_state.current_topic
    )
    
    question = get_unique_question(st.session_state.current_topic, difficulty)
    
    if question:
        st.session_state.current_question = question
        st.session_state.asked_questions.append(question['question_id'])
        st.session_state.question_start_time = datetime.now()
        st.session_state.show_feedback = False
        st.session_state.show_hint = False
        st.session_state.hints_used_current = 0

def process_answer(answer_given):
    """Process student's answer WITH GAMIFICATION"""
    question = st.session_state.current_question
    time_spent = calculate_time_spent()
    
    is_correct = (answer_given == question['correct_answer'])
    
    # Calculate XP
    xp_earned = gamification.calculate_xp(
        is_correct,
        question['difficulty'],
        time_spent,
        st.session_state.hints_used_current
    )
    
    # Update student XP
    student = db.get_student(st.session_state.student_id)
    new_total_xp = student.get('total_xp', 0) + xp_earned
    db.update_student(st.session_state.student_id, {'total_xp': new_total_xp})
    
    # Track session XP
    st.session_state.session_xp_earned += xp_earned
    
    # Check for new badges
    new_badges = gamification.check_new_badges(st.session_state.student_id)
    if new_badges:
        st.session_state.new_badges.extend(new_badges)
    
    # Log attempt
    attempt_data = {
        'student_id': st.session_state.student_id,
        'session_id': st.session_state.session_id,
        'question_id': question['question_id'],
        'topic': question['topic'],
        'answer_given': answer_given,
        'correct_answer': question['correct_answer'],
        'is_correct': is_correct,
        'time_spent_seconds': time_spent,
        'hints_used': st.session_state.hints_used_current,
        'difficulty_level': question['difficulty'],
        'attempt_number': 1,
        'xp_earned': xp_earned
    }
    
    db.log_attempt(attempt_data)
    
    # Update BKT knowledge state
    ai_engine.update_knowledge_state(
        st.session_state.student_id,
        question['topic'],
        is_correct
    )
    
    # Update session stats
    st.session_state.questions_in_session += 1
    if is_correct:
        st.session_state.correct_in_session += 1
    
    # Generate feedback
    if is_correct:
        is_fast = time_spent < 20
        feedback = feedback_generator.generate_correct_feedback(
            st.session_state.student_id,
            question,
            time_spent,
            is_fast
        )
        feedback['xp_earned'] = xp_earned
    else:
        feedback = feedback_generator.generate_incorrect_feedback(
            st.session_state.student_id,
            question,
            answer_given,
            attempt_number=1
        )
        feedback['xp_earned'] = xp_earned
    
    st.session_state.feedback_data = feedback
    st.session_state.show_feedback = True
    
    st.rerun()

def display_feedback():
    """Display feedback message WITH XP"""
    feedback = st.session_state.feedback_data
    
    if not feedback:
        return
    
    feedback_type = feedback.get('type', 'info')
    
    if feedback_type == 'success':
        st.success(feedback.get('title', 'Correct!'))
    elif feedback_type == 'error':
        st.error(feedback.get('title', 'Incorrect'))
    elif feedback_type == 'achievement':
        st.balloons()
        st.success(feedback.get('title', 'Achievement!'))
    else:
        st.info(feedback.get('title', 'Feedback'))
    
    for msg in feedback.get('messages', []):
        st.write(msg)
    
    # Show XP earned
    xp_earned = feedback.get('xp_earned', 0)
    st.info(f"**+{xp_earned} XP earned!** 🌟")
    
    # Show new badges
    if st.session_state.new_badges:
        st.success("🏆 **New Badge(s) Unlocked!**")
        for badge in st.session_state.new_badges:
            st.write(f"{badge['name']}: {badge['description']}")
        st.session_state.new_badges = []  # Clear after showing
    
    if feedback_type == 'error':
        with st.expander("📖 See Explanation"):
            st.write(st.session_state.current_question.get('explanation', 'No explanation available'))
    
    # Next question button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("➡️ Next Question", use_container_width=True, type="primary", key="next_q_btn"):
            st.session_state.current_question = None
            st.session_state.show_feedback = False
            st.session_state.feedback_data = None
            st.rerun()

def show_session_complete():
    """Show session completion screen WITH GAMIFICATION"""
    accuracy = (st.session_state.correct_in_session / 
               st.session_state.questions_in_session * 100) if st.session_state.questions_in_session > 0 else 0
    
    st.markdown(f"""
    <div class='session-complete'>
        <h1>🎉 Session Complete!</h1>
        <h2>Great work on completing {st.session_state.questions_in_session} questions!</h2>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Questions", st.session_state.questions_in_session)
    
    with col2:
        st.metric("Correct", st.session_state.correct_in_session)
    
    with col3:
        st.metric("Accuracy", f"{accuracy:.1f}%")
    
    with col4:
        st.metric("XP Earned", st.session_state.session_xp_earned)
    
    # Show badges earned
    if st.session_state.new_badges:
        st.success("🏆 **Badges Earned This Session!**")
        for badge in st.session_state.new_badges:
            st.write(f"**{badge['name']}**: {badge['description']}")
    
    # AI-powered insights
    st.subheader("📊 Session Insights")
    
    if accuracy >= 80:
        st.success("🌟 Excellent performance! You're mastering this topic!")
        next_difficulty = "Advanced" if accuracy >= 90 else "Intermediate"
        st.info(f"💡 Ready for {next_difficulty} level questions")
    elif accuracy >= 60:
        st.info("👍 Good job! Keep practicing to improve!")
        st.info("💡 Focus on understanding concepts deeply")
    else:
        st.warning("💪 Keep trying! Practice makes perfect!")
        st.info("💡 Review the explanations and try easier questions")
    
    # Action buttons
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Practice Again", use_container_width=True, type="primary"):
            start_new_session(st.session_state.current_topic)
    
    with col2:
        if st.button("🏠 Back to Dashboard", use_container_width=True):
            st.session_state.page = 'dashboard'
            st.rerun()

# ============================================
# PAGE: PROGRESS
# ============================================
def page_progress():
    render_sidebar()
    
    st.title("📈 Your Progress")
    
    student = db.get_student(st.session_state.student_id)
    metrics = db.get_performance_metrics(st.session_state.student_id)
    
    # Overall stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Questions", metrics['total_attempts'])
    
    with col2:
        st.metric("Average Time", f"{metrics['avg_time']:.1f}s")
    
    with col3:
        st.metric("Hints Used", f"{metrics['avg_hints']:.2f}")
    
    # Topic-wise mastery
    st.subheader("📊 Topic Mastery")
    
    mastery_data = []
    for topic_key, topic_name in config.TOPICS.items():
        mastery = db.get_topic_mastery(st.session_state.student_id, topic_key)
        mastery_data.append({
            'Topic': topic_name,
            'Mastery': mastery
        })
    
    if mastery_data:
        df = pd.DataFrame(mastery_data)
        fig = px.bar(df, x='Topic', y='Mastery', color='Mastery',
                     color_continuous_scale='viridis',
                     title="Mastery Level by Topic")
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent attempts
    st.subheader("📝 Recent Attempts")
    recent = db.get_recent_attempts(st.session_state.student_id, limit=10)
    
    if recent:
        df_recent = pd.DataFrame(recent)
        display_cols = ['topic', 'difficulty_level', 'is_correct', 'time_spent_seconds']
        available_cols = [col for col in display_cols if col in df_recent.columns]
        
        if available_cols:
            df_display = df_recent[available_cols].copy()
            df_display['Result'] = df_recent['is_correct'].apply(lambda x: '✅' if x else '❌')
            if 'xp_earned' in df_recent.columns:
                df_display['XP'] = df_recent['xp_earned']
            st.dataframe(df_display, use_container_width=True)

# ============================================
# PAGE: AI INSIGHTS
# ============================================
def page_ai_insights():
    render_sidebar()
    
    st.title("🤖 AI-Powered Learning Insights")
    
    student = db.get_student(st.session_state.student_id)
    
    if not student:
        st.error("Student not found")
        return
    
    # Check if student has enough data
    if student.get('total_questions', 0) < 3:
        st.warning("⚠️ Not enough data yet! Complete at least 3 questions to see AI insights.")
        
        if st.button("Start Practice Now"):
            st.session_state.page = 'dashboard'
            st.rerun()
        return
    
    # Get comprehensive AI insights
    insights = ai_engine.get_comprehensive_insights(st.session_state.student_id)
    
    # Learning Profile
    st.subheader("👤 Your Learning Profile")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Learner Type", insights['learner_type'])
    
    with col2:
        profile = insights.get('learning_profile', {})
        cluster_name = profile.get('cluster_name', 'General Learner')
        st.metric("Learning Style", cluster_name)
    
    with col3:
        accuracy = insights['overall_metrics']['accuracy'] * 100
        st.metric("Overall Accuracy", f"{accuracy:.1f}%")
    
    # Skill Mastery Radar Chart
    st.subheader("📊 Skill Mastery Analysis (Bayesian Knowledge Tracing)")
    
    skill_mastery = insights['skill_mastery']
    
    if skill_mastery:
        skills = [s.title() for s in skill_mastery.keys()]
        mastery_probs = [skill_mastery[s]['probability'] * 100 for s in skill_mastery.keys()]
        predicted_next = [skill_mastery[s]['predicted_next'] * 100 for s in skill_mastery.keys()]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=mastery_probs,
            theta=skills,
            fill='toself',
            name='Current Mastery',
            line_color='#667eea'
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=predicted_next,
            theta=skills,
            fill='toself',
            name='Predicted Next Performance',
            line_color='#764ba2',
            opacity=0.6
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title="Your Knowledge State Prediction"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Strengths and Weaknesses
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💪 Strengths")
        if insights['strengths']:
            for strength in insights['strengths']:
                st.success(f"**{strength['skill'].title()}**: {strength['mastery']:.1%} mastery - {strength['status']}")
        else:
            st.info("Keep practicing to build strengths!")
    
    with col2:
        st.subheader("📚 Areas to Improve")
        if insights['areas_to_improve']:
            for area in insights['areas_to_improve']:
                st.warning(f"**{area['skill'].title()}**: {area['mastery']:.1%} mastery - {area['status']}")
        else:
            st.success("Great job! All areas are strong!")
    
    # AI Recommendations
    st.subheader("🎯 Personalized AI Recommendations")
    
    for i, rec in enumerate(insights['ai_recommendations'], 1):
        st.markdown(f"**{i}.** {rec}")
    
    # Next Recommended Skill
    next_skill = insights['next_recommended_skill']
    
    st.info(f"**🎓 Next Focus:** Practice {next_skill['skill'].title()} - {next_skill['reason']}")

# ============================================
# PAGE: LEADERBOARD (NEW!)
# ============================================
def page_leaderboard():
    render_sidebar()
    
    st.title("🏆 Leaderboard")
    
    tab1, tab2, tab3 = st.tabs(["🌟 All Time", "📅 Weekly", "📊 Monthly"])
    
    with tab1:
        display_leaderboard('all_time')
    
    with tab2:
        display_leaderboard('weekly')
    
    with tab3:
        display_leaderboard('monthly')

def display_leaderboard(leaderboard_type):
    """Display leaderboard rankings"""
    rankings = leaderboard_engine.get_leaderboard(leaderboard_type, limit=10)
    
    if not rankings:
        st.info("No data available yet. Start practicing to appear on the leaderboard!")
        return
    
    # Show current user's rank
    my_rank = leaderboard_engine.get_student_rank(st.session_state.student_id)
    
    if my_rank:
        st.info(f"**Your Rank:** #{my_rank['rank']} out of {my_rank['total_students']} students (Top {my_rank['percentile']:.1f}%)")
    
    st.markdown("---")
    
    # Display top 10
    for ranking in rankings:
        rank = ranking['rank']
        
        if rank <= 3:
            rank_class = f"rank-{rank}"
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}[rank]
        else:
            rank_class = "rank-other"
            medal = ""
        
        st.markdown(f"""
        <div class="leaderboard-row">
            <div class="rank-badge {rank_class}">{medal if medal else rank}</div>
            <div style="flex: 1;">
                <strong style="font-size: 18px;">{ranking['name']}</strong>
                <div style="font-size: 14px; color: #666;">
                    Level {ranking['level']} • {ranking['total_xp']} XP • {ranking['accuracy']} Accuracy • {ranking['badges']} Badges
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ============================================
# PAGE: BADGES (NEW!)
# ============================================
def page_badges():
    render_sidebar()
    
    st.title("🎖️ Your Badge Collection")
    
    student = db.get_student(st.session_state.student_id)
    
    # ADD THIS CHECK
    if not student:
        st.error("Student not found. Please log in again.")
        if st.button("Return to Login"):
            st.session_state.page = 'landing'
            st.rerun()
        return
    
    earned_badges = set(student.get('badges', []))
    
    st.subheader(f"Earned: {len(earned_badges)} / {len(gamification.badges)}")
    
    # Show all badges
    for badge_id, badge_info in gamification.badges.items():
        is_earned = badge_id in earned_badges
        
        col1, col2 = st.columns([1, 4])
        
        with col1:
            emoji = badge_info['name'].split()[0]
            if is_earned:
                st.markdown(f"## {emoji}")
            else:
                st.markdown(f"## 🔒")
        
        with col2:
            if is_earned:
                st.success(f"**{badge_info['name']}**")
                st.write(badge_info['description'])
            else:
                st.info(f"**{badge_info['name']}** (Locked)")
                st.write(badge_info['description'])
        
        st.markdown("---")

# ============================================
# MAIN ROUTER
# ============================================
def main():
    page = st.session_state.get('page', 'landing')
    
    if page == 'landing':
        page_landing()
    elif page == 'dashboard':
        page_dashboard()
    elif page == 'quiz':
        page_quiz()
    elif page == 'progress':
        page_progress()
    elif page == 'ai_insights':
        page_ai_insights()
    elif page == 'leaderboard':
        page_leaderboard()
    elif page == 'badges':
        page_badges()
    elif page == 'progress_report':  # NEW
        page_progress_report()
    elif page == 'study_plan':  # NEW
        page_study_plan()
    elif page == 'teacher_dashboard':  # NEW
        page_teacher_dashboard()
    elif st.session_state.page == 'teacher_view':  # ADD THIS
        page_teacher_view()


if __name__ == "__main__":
    main()
