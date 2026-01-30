import streamlit as st
import agent_engine as engine
import datetime
import pandas as pd

# Page Config
st.set_page_config(page_title="AI Exam Preparation Agent", layout="wide", page_icon="🎓")

# Custom CSS for Immersive AI Mentor UI
st.markdown("""
<style>
    /* === ANIMATION SYSTEM === */
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    @keyframes slideUp {
        from { 
            opacity: 0;
            transform: translateY(20px);
        }
        to { 
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes scaleIn {
        from {
            opacity: 0;
            transform: scale(0.95);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    @keyframes shimmer {
        0% { background-position: -1000px 0; }
        100% { background-position: 1000px 0; }
    }

    /* === GLOBAL THEME === */
    .stApp {
        background-color: #0B0F14;
        color: #E0E0E0;
        animation: fadeIn 0.3s ease-out;
    }

    /* === IMMERSIVE TAB NAVIGATION === */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: transparent;
        border-bottom: 2px solid #222834;
        padding-bottom: 4px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #151A21 !important;
        border: 1px solid #222834 !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 10px 24px !important;
        color: #7A7A7A !important;
        font-weight: 600 !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin-right: 4px;
        position: relative;
        overflow: hidden;
    }
    
    .stTabs [data-baseweb="tab"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(91, 140, 255, 0.1), transparent);
        transition: left 0.5s;
    }
    
    .stTabs [data-baseweb="tab"]:hover::before {
        left: 100%;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #222834 !important;
        color: #5B8CFF !important;
        border-bottom: 3px solid #5B8CFF !important;
        box-shadow: 0 -4px 12px rgba(91, 140, 255, 0.15);
        transform: translateY(-2px);
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #E0E0E0 !important;
        border-color: #31394a !important;
        transform: translateY(-1px);
    }

    /* === ANIMATED CARD SYSTEM === */
    .card {
        background: #151A21;
        border: 1px solid #222834;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        animation: slideUp 0.5s ease-out;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .card:hover {
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
        transform: translateY(-2px);
    }

    /* === IMMERSIVE METRIC CARDS === */
    .metric-card {
        text-align: left;
        padding: 24px;
        background: linear-gradient(135deg, #151A21 0%, #1a1f28 100%);
        border-radius: 12px;
        border: 1px solid #222834;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        animation: scaleIn 0.4s ease-out;
        position: relative;
        overflow: hidden;
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(91, 140, 255, 0.03) 0%, transparent 70%);
        opacity: 0;
        transition: opacity 0.3s;
    }
    
    .metric-card:hover::before {
        opacity: 1;
    }
    
    .metric-card:hover { 
        transform: translateY(-4px) scale(1.02);
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.3);
        border-color: #2a3344;
    }
    
    .metric-value {
        font-size: 38px;
        font-weight: 700;
        color: #5B8CFF;
        margin-bottom: 4px;
        text-shadow: 0 0 20px rgba(91, 140, 255, 0.2);
        letter-spacing: -1px;
    }
    
    .metric-label {
        color: #A0A0A0;
        font-size: 12px;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 1.2px;
    }

    /* === ENGAGING TOPIC MASTERY === */
    .topic-card {
        padding: 16px 20px;
        background: #1c232d;
        border-radius: 10px;
        margin-bottom: 12px;
        border: 1px solid #222834;
        display: flex;
        align-items: center;
        gap: 16px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        animation: slideUp 0.4s ease-out;
        cursor: default;
    }
    
    .topic-card:hover { 
        border-color: #5B8CFF;
        background: #222834;
        transform: translateX(8px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    }
    
    /* Semantic Borders with Glow */
    .weak { 
        border-left: 5px solid #D16D6A;
        box-shadow: -4px 0 8px rgba(209, 109, 106, 0.1);
    }
    .average { 
        border-left: 5px solid #E6C07B;
        box-shadow: -4px 0 8px rgba(230, 192, 123, 0.1);
    }
    .strong { 
        border-left: 5px solid #6FBF9A;
        box-shadow: -4px 0 8px rgba(111, 191, 154, 0.1);
    }

    /* === FOCUSED QUIZ EXPERIENCE === */
    .quiz-card {
        background: linear-gradient(135deg, #151A21 0%, #1a1f28 100%);
        border: 1px solid #262c38;
        border-radius: 16px;
        padding: 40px;
        margin: 20px 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.4);
        animation: fadeIn 0.4s ease-out;
    }
    
    /* Satisfying Answer Feedback */
    .correct-feedback { 
        border: 2px solid #6FBF9A !important; 
        background: linear-gradient(135deg, rgba(111, 191, 154, 0.1) 0%, rgba(111, 191, 154, 0.05) 100%) !important;
        box-shadow: 0 4px 12px rgba(111, 191, 154, 0.2) !important;
        animation: scaleIn 0.3s ease-out;
    }
    
    .incorrect-feedback { 
        border: 2px solid #D16D6A !important; 
        background: linear-gradient(135deg, rgba(209, 109, 106, 0.1) 0%, rgba(209, 109, 106, 0.05) 100%) !important;
        box-shadow: 0 4px 12px rgba(209, 109, 106, 0.2) !important;
        animation: scaleIn 0.3s ease-out;
    }

    /* === INTERACTIVE BUTTONS === */
    .stButton > button {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border-radius: 8px;
        font-weight: 600;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }
    
    .primary-btn button {
        background: linear-gradient(135deg, #5B8CFF 0%, #4A7BE0 100%) !important;
        border: none !important;
        color: white !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        box-shadow: 0 4px 12px rgba(91, 140, 255, 0.3);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .primary-btn button:hover {
        background: linear-gradient(135deg, #4A7BE0 0%, #3968d4 100%) !important;
        box-shadow: 0 6px 20px rgba(91, 140, 255, 0.4);
        transform: translateY(-2px) scale(1.02);
    }
    
    /* === SMOOTH PROGRESS BAR === */
    .stProgress > div > div > div { 
        background: linear-gradient(90deg, #5B8CFF 0%, #4A7BE0 100%);
        border-radius: 4px;
        height: 8px;
        transition: width 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* === IMMERSIVE EXPLANATION === */
    .explanation-box {
        background: linear-gradient(135deg, #1A212B 0%, #1d2530 100%);
        border: 1px solid #31394a;
        border-left: 4px solid #5B8CFF;
        border-radius: 12px;
        padding: 24px;
        margin-top: 24px;
        animation: slideUp 0.5s ease-out;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }
    
    .explanation-header {
        color: #5B8CFF;
        font-weight: 700;
        font-size: 14px;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .explanation-content {
        color: #C0C0C0;
        font-size: 15px;
        line-height: 1.7;
    }
    
    /* === STAGGERED ANIMATION DELAYS === */
    .element-1 { animation-delay: 0.1s; }
    .element-2 { animation-delay: 0.2s; }
    .element-3 { animation-delay: 0.3s; }
    .element-4 { animation-delay: 0.4s; }
</style>
""", unsafe_allow_html=True)

# Session State Initialization
if 'student_data' not in st.session_state:
    st.session_state.student_data = engine.load_data()
if 'quiz_active' not in st.session_state:
    st.session_state.quiz_active = False

# Sidebar - Setup
with st.sidebar:
    st.title("🎯 Exam Settings")
    if not st.session_state.student_data:
        st.subheader("Configure Your Prep")
        # Category Selection
        categories = list(engine.EXAM_CATEGORIES.keys())
        selected_cat = st.selectbox("Exam Category", categories)
        
        # Exam Selection
        exams = engine.EXAM_CATEGORIES[selected_cat]
        selected_exam = st.selectbox("Specific Exam", exams)
        
        exam_date = st.date_input("Exam Date", min_value=datetime.date.today(), value=datetime.date.today() + datetime.timedelta(days=60))
        
        if st.button("Initialize Agent"):
            st.session_state.student_data = engine.initialize_exam(selected_exam, str(exam_date))
            st.success(f"Started preparation for {selected_exam}!")
            st.rerun()
    else:
        st.success(f"Preparing for: **{st.session_state.student_data.get('exam_name')}**")
        st.write(f"📅 Date: {st.session_state.student_data.get('exam_date')}")
        
        st.divider()
        if st.button("🚨 Reset Prep (Clear All)"):
            engine.reset_exam()
            st.session_state.student_data = {}
            st.rerun()

# Main UI
st.title("🛡️ AI Exam Preparation Agent")

if not st.session_state.student_data:
    st.info("👋 Welcome! Select your target exam in the sidebar to begin your personalized journey.")
    st.image("https://images.unsplash.com/photo-1434030216411-0b793f4b4173?ixlib=rb-1.2.1&auto=format&fit=crop&w=1350&q=80", caption="Prepare with Intelligence")
else:
    tab1, tab2, tab3 = st.tabs(["📊 Performance Dashboard", "📝 Adaptive Quiz", "📅 Revision Strategy"])
    
    # 1. Dashboard
    with tab1:
        data = st.session_state.student_data
        st.title(f"{data['exam_name']} Progress")
        
        days_left = engine.get_days_remaining(data.get("exam_date"))
        stats = data.get("overall_stats", {})
        
        # Stats Row - Minimalist Metric Cards
        c1, c2, c3, c4 = st.columns(4)
        with c1: 
            st.markdown(f'<div class="metric-card"><div class="metric-label">Days Until Exam</div><div class="metric-value">{days_left}</div></div>', unsafe_allow_html=True)
        with c2: 
            st.markdown(f'<div class="metric-card"><div class="metric-label">Total Tests Taken</div><div class="metric-value">{stats.get("tests_taken", 0)}</div></div>', unsafe_allow_html=True)
        with c3: 
            st.markdown(f'<div class="metric-card"><div class="metric-label">Questions Completed</div><div class="metric-value">{stats.get("questions_attempted", 0)}</div></div>', unsafe_allow_html=True)
        
        total_q = stats.get("questions_attempted", 0)
        acc = (stats.get("total_correct", 0) / total_q * 100) if total_q > 0 else 0
        with c4: 
            st.markdown(f'<div class="metric-card"><div class="metric-label">Performance Accuracy</div><div class="metric-value">{acc:.1f}%</div></div>', unsafe_allow_html=True)
        
        st.divider()
        
        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader(" Topic Mastery")
            strong, avg, weak = engine.classify_topics(data.get("performance", {}))
            
            if not any([strong, avg, weak]):
                st.info("💡 Complete your first quiz to see your strengths and weaknesses!")
            else:
                # Weak at the top
                for t in weak:
                    st.markdown(f'<div class="topic-card weak">{t}</div>', unsafe_allow_html=True)
                for t in avg:
                    st.markdown(f'<div class="topic-card average">{t}</div>', unsafe_allow_html=True)
                for t in strong:
                    st.markdown(f'<div class="topic-card strong">{t}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col_r:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("📈 Performance Trend")
            if data.get("history"):
                h_df = pd.DataFrame(data["history"])
                h_df['Accuracy'] = (h_df['score'] / h_df['total']) * 100
                st.line_chart(h_df.set_index('date')['Accuracy'])
            else:
                st.write("No history to display yet.")
            st.markdown('</div>', unsafe_allow_html=True)

    # 2. Quiz Interface
    with tab2:
        st.title("🧩 Smart Quiz Generator")
        
        if not st.session_state.quiz_active:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            # Dynamic Subject Selection
            subjects = engine.get_subjects_for_exam(data['exam_name'])
            
            col_x, col_y, col_z = st.columns([2, 2, 1])
            sel_subject = col_x.selectbox("Target Subject", subjects)
            sel_topic = col_y.text_input("Specific Topic", value="Any Topic")
            sel_num = col_z.selectbox("Questions", [5, 10, 20, 50])
            
            st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
            if st.button("Start Adaptive Test 🚀", use_container_width=True):
                with st.spinner("AI is personalizing your session..."):
                    strong, avg, weak = engine.classify_topics(data.get("performance", {}))
                    ctx = f"Weak: {weak}, Strong: {strong}"
                    questions = engine.generate_quiz(data['exam_name'], sel_subject, sel_topic, sel_num, ctx)
                    
                    if questions:
                        st.session_state.current_quiz = questions
                        st.session_state.quiz_active = True
                        st.session_state.quiz_subject = sel_subject
                        st.session_state.user_answers = [None] * len(questions)
                        st.session_state.current_q_idx = 0
                        st.session_state.q_answered = False
                        st.rerun()
            st.markdown('</div></div>', unsafe_allow_html=True)
        else:
            q_list = st.session_state.current_quiz
            idx = st.session_state.current_q_idx
            q = q_list[idx]
            total_qs = len(q_list)

            # Sidebar Submit Button (Always Visible)
            with st.sidebar:
                st.divider()
                st.subheader("🏁 Quiz Control")
                if st.button("🚀 Submit Test Now", type="secondary", use_container_width=True):
                    st.session_state.show_confirm_submit = True
                
                if st.session_state.get('show_confirm_submit'):
                    st.warning("You have unanswered questions. Submit early?")
                    c_left, c_right = st.columns(2)
                    if c_left.button("Yes, Submit", key="confirm_yes"):
                        # Filter to only questions answered so far
                        answered_indices = [i for i, ans in enumerate(st.session_state.user_answers) if ans is not None]
                        answered_quiz = [q_list[i] for i in answered_indices]
                        answered_user_answers = [st.session_state.user_answers[i] for i in answered_indices]
                        
                        if answered_quiz:
                            score, total = engine.update_performance(
                                answered_user_answers, 
                                answered_quiz, 
                                st.session_state.quiz_subject
                            )
                            st.session_state.last_score = (score, total)
                        else:
                            st.session_state.last_score = (0, 0)
                            
                        st.session_state.quiz_active = False
                        st.session_state.show_confirm_submit = False
                        st.session_state.student_data = engine.load_data()
                        st.rerun()
                    if c_right.button("No, Continue", key="confirm_no"):
                        st.session_state.show_confirm_submit = False
                        st.rerun()

            # Immersive UI: Progress Indicator
            st.write(f"### 🎯 Question {idx + 1} of {total_qs}")
            st.progress((idx + 1) / total_qs)
            st.caption(f"📍 Subject: {st.session_state.quiz_subject} | Topic: {q.get('topic', 'General')}")
            
            # Display Question Card (Fade-in handled by CSS)
            st.markdown(f"""
                <div class="quiz-card">
                    <h2 style="margin: 0; line-height: 1.4; color: #E0E0E0; font-weight: 600;">{q['question']}</h2>
                </div>
            """, unsafe_allow_html=True)
            
            options = q['options']
            
            # Simple Clickable Option Buttons
            for i, opt in enumerate(options):
                opt_key = f"opt_{idx}_{i}"
                
                if st.session_state.q_answered:
                    user_choice = st.session_state.user_answers[idx]
                    correct_choice = q['correct_answer']
                    
                    # Muted Border-only Feedback
                    border_class = ""
                    if opt == correct_choice:
                        border_class = "correct-feedback"
                        st.markdown(f'<div class="topic-card {border_class}">✅ {chr(65+i)}. {opt}</div>', unsafe_allow_html=True)
                    elif opt == user_choice:
                        border_class = "incorrect-feedback"
                        st.markdown(f'<div class="topic-card {border_class}">❌ {chr(65+i)}. {opt}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="topic-card" style="opacity: 0.6;">{chr(65+i)}. {opt}</div>', unsafe_allow_html=True)
                else:
                    if st.button(f"{chr(65+i)}. {opt}", key=opt_key, use_container_width=True):
                        st.session_state.user_answers[idx] = opt
                        st.session_state.q_answered = True
                        st.rerun()

            # Learning Reinforcement - Explanation Box
            if st.session_state.q_answered:
                st.markdown(f"""
                <div class="explanation-box">
                    <div class="explanation-header">🧠 Insight & Concept</div>
                    <div class="explanation-content">{q.get('explanation', 'Explanation being processed...')}</div>
                </div>
                """, unsafe_allow_html=True)

            st.divider()
            
            # Navigation Logic
            col_l, col_r = st.columns([1, 1])
            
            if st.session_state.q_answered:
                st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
                if idx + 1 < total_qs:
                    if col_r.button("Continue to Next ➡️", use_container_width=True):
                        st.session_state.current_q_idx += 1
                        st.session_state.q_answered = False
                        st.rerun()
                else:
                    if col_r.button("🏁 Complete Session", use_container_width=True):
                        score, total = engine.update_performance(
                            st.session_state.user_answers, 
                            q_list, 
                            st.session_state.quiz_subject
                        )
                        st.session_state.last_score = (score, total)
                        st.session_state.quiz_active = False
                        st.session_state.student_data = engine.load_data()
                        st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("💡 **Tip:** Evaluate all options carefully before selecting. Your master score depends on accuracy!")

    # Show results
    if not st.session_state.quiz_active and 'last_score' in st.session_state:
        score, total = st.session_state.last_score
        st.balloons()
        st.markdown('<div class="card" style="text-align: center;">', unsafe_allow_html=True)
        st.success(f"## 🏁 Quiz Completed! Your Result: {score}/{total}")
        
        acc = (score/total*100) if total > 0 else 0
        st.write(f"### Accuracy: **{acc:.1f}%**")
        st.write("Your mastery profile has been updated.")
        
        st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
        if st.button("Back to Dashboard", use_container_width=True):
            del st.session_state.last_score
            st.rerun()
        st.markdown('</div></div>', unsafe_allow_html=True)

    # 3. Revision Plan
    with tab3:
        st.title("📅 Adaptive Revision Strategy")
        plan = engine.generate_revision_plan()
        
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.write(f"### 🎯 Target Exam: <span style='color: #9C27B0;'>{plan['exam']}</span>", unsafe_allow_html=True)
        st.write(f"⏳ **Days to go:** {plan['days_left']}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        col_pa, col_ma = st.columns(2)
        
        with col_pa:
            st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
            st.subheader("🚀 Critical Areas")
            if plan['priority_topics']:
                for t in plan['priority_topics']:
                    st.markdown(f'<div class="topic-card weak">⚠️ <b>{t}</b></div>', unsafe_allow_html=True)
            else:
                st.success("No weak topics! Focus on maintenance.")
            st.markdown('</div>', unsafe_allow_html=True)
            
        with col_ma:
            st.markdown('<div class="card" style="height: 100%;">', unsafe_allow_html=True)
            st.subheader("🛡️ Maintenance Topics")
            if plan['maintenance_topics']:
                for t in plan['maintenance_topics']:
                    st.markdown(f'<div class="topic-card strong">💪 <b>{t}</b></div>', unsafe_allow_html=True)
            else:
                st.write("Start practicing to identify your strengths!")
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.divider()
        
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📋 Implementation Guide")
        for step in plan['schedule']:
            st.info(f"💡 {step}")
        st.markdown('</div>', unsafe_allow_html=True)
            
        st.markdown("""
        <div style="background: rgba(156, 39, 176, 0.1); padding: 20px; border-radius: 12px; border-left: 4px solid #9C27B0;">
            <b>Pro-Tip:</b> Focus during your 'Golden Hours' (when you are most alert) on your <b>Critical Areas</b>. 
            Consistency is more important than duration.
        </div>
        """, unsafe_allow_html=True)

# Final Aesthetic Anchor
st.markdown('<div style="height: 100px;"></div>', unsafe_allow_html=True)
