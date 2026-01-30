import os
import json
import datetime
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

DATA_FILE = "student_data.json"

# Comprehensive Exam Data Mapping
EXAM_CATEGORIES = {
    "ENGINEERING & MEDICAL": [
        "JEE Main", "JEE Advanced", "NEET (UG)", "NEET PG", "AIIMS Entrance", "BITSAT", "VITEEE", "SRMJEEE"
    ],
    "GOVERNMENT & COMPETITIVE": [
        "UPSC Civil Services", "UPSC CDS", "UPSC NDA", "SSC CGL", "SSC CHSL", "SSC GD", 
        "Banking Exams (IBPS PO, Clerk)", "SBI PO / Clerk", "RBI Grade B", "State PSC", 
        "Bihar Police", "State Police Exams", "Railway Exams (RRB NTPC, Group D)", "CTET", "State TET"
    ],
    "COMMERCE & FINANCE": [
        "CA Foundation", "CA Intermediate", "CA Final", "CS", "CMA", "CFA (Level 1, 2, 3)"
    ],
    "ENTRANCE & APTITUDE": [
        "CUET (UG / PG)", "CAT", "XAT", "SNAP", "NMAT", "MAT", "GMAT", "GRE"
    ],
    "GENERAL": [
        "CET", "Olympiads", "School Board Exams (Class 10 / 12)", "Other Competitive Exam"
    ]
}

EXAM_SUBJECTS = {
    "NEET (UG)": ["Biology", "Physics", "Chemistry"],
    "JEE Main": ["Physics", "Chemistry", "Mathematics"],
    "JEE Advanced": ["Physics", "Chemistry", "Mathematics"],
    "UPSC Civil Services": ["Polity", "History", "Geography", "Economics", "Environment", "Science & Tech", "Current Affairs"],
    "SSC CGL": ["Quantitative Aptitude", "General Intelligence & Reasoning", "General Awareness", "English Comprehension"],
    "Banking Exams (IBPS PO, Clerk)": ["Reasoning Ability", "Quantitative Aptitude", "English Language", "General/Financial Awareness", "Computer Aptitude"],
    "CAT": ["Verbal Ability & Reading Comprehension", "Data Interpretation & Logical Reasoning", "Quantitative Ability"],
    "CA Foundation": ["Principles and Practice of Accounting", "Business Laws", "Quantitative Aptitude", "Business Economics"],
    "CUET (UG / PG)": ["Language", "Domain Specific (Science/Arts/Commerce)", "General Test"],
    "School Board Exams (Class 10 / 12)": ["Science", "Mathematics", "Social Science", "English", "Hindi/Regional Language"],
}

def get_subjects_for_exam(exam_name):
    # Default fallback for exams not explicitly mapped
    default_subjects = ["General Aptitude", "General Knowledge", "Subject Specific"]
    return EXAM_SUBJECTS.get(exam_name, default_subjects)

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def reset_exam():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    return {"message": "All stored progress cleared."}

def initialize_exam(exam_name, exam_date):
    data = {
        "exam_name": exam_name,
        "exam_date": exam_date,
        "history": [],
        "performance": {}, # {subject: {topic: {"attempted": 0, "correct": 0}}}
        "overall_stats": {
            "tests_taken": 0,
            "questions_attempted": 0,
            "total_correct": 0
        }
    }
    save_data(data)
    return data

def get_days_remaining(exam_date_str):
    try:
        exam_date = datetime.datetime.strptime(exam_date_str, "%Y-%m-%d").date()
        today = datetime.date.today()
        delta = exam_date - today
        return max(0, delta.days)
    except:
        return 0

def classify_topics(performance_data):
    strong, average, weak = [], [], []
    for subject, topics in performance_data.items():
        for topic, stats in topics.items():
            if stats["attempted"] == 0:
                continue
            accuracy = (stats["correct"] / stats["attempted"]) * 100
            topic_info = f"{subject} > {topic}"
            if accuracy >= 70:
                strong.append(topic_info)
            elif accuracy >= 50:
                average.append(topic_info)
            else:
                weak.append(topic_info)
    return strong, average, weak

def generate_quiz(exam, subject, topic, num_questions, performance_context=""):
    all_questions = []
    generated_count = 0
    max_retries_per_chunk = 3
    total_attempts = 0
    max_total_attempts = 15 # Absolute limit to prevent infinite loops
    
    while generated_count < num_questions and total_attempts < max_total_attempts:
        total_attempts += 1
        remaining = num_questions - generated_count
        chunk_size = min(10, remaining) # Default chunk size 10
        
        # Strict context building
        if topic != "Any Topic":
            focus_clause = f"STRICTLY and ONLY on the topic '{topic}'. DO NOT include adjacent or related topics."
        else:
            focus_clause = f"on various topics within the subject '{subject}'."
            
        prompt = f"""
        Generate EXACTLY {chunk_size} MCQ questions for the {exam} exam.
        SUBJECT: {subject}
        TOPIC FOCUS: {focus_clause}
        
        LEARNER DIFFICULTY: {performance_context}
        
        CRITICAL CONSTRAINTS:
        1. Every single question MUST be strictly within the subject '{subject}'.
        2. If a topic is specified, every question MUST be strictly within that topic.
        3. DO NOT broaden the scope. NO cross-subject or interdisciplinary questions.
        4. Return ONLY a valid JSON array of objects.
        
        JSON SCHEMA PER OBJECT:
        {{
            "question": "string",
            "options": ["string", "string", "string", "string"],
            "correct_answer": "string",
            "subject": "{subject}",
            "topic": "string",
            "explanation": "A concise, exam-focused explanation. Include why the correct answer is right and the key concept to remember."
        }}
        """
        
        retries = 0
        while retries < max_retries_per_chunk:
            try:
                completion = client.chat.completions.create(
                    model="openai/gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a specialized examiner and educator. You provide clear questions and concise learning explanations. You respond ONLY with JSON arrays."},
                        {"role": "user", "content": prompt}
                    ]
                )
                content = completion.choices[0].message.content
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                chunk_data = json.loads(content)
                
                if isinstance(chunk_data, list):
                    valid_in_chunk = []
                    for q in chunk_data:
                        # 1. Structural Validation
                        if all(k in q for k in ("question", "options", "correct_answer", "topic")) and len(q["options"]) == 4:
                            # 2. STRICT SUBJECT & TOPIC LOCK VALIDATION
                            ai_subject = q.get("subject", "").lower()
                            ai_topic = q.get("topic", "").lower()
                            
                            subj_match = ai_subject == subject.lower() or subject.lower() in ai_subject
                            
                            # Topic match check (if specified)
                            topic_match = True
                            if topic != "Any Topic":
                                # AI topic should contain our target topic or vice-versa to be valid
                                topic_match = topic.lower() in ai_topic or ai_topic in topic.lower()
                            
                            if subj_match and topic_match:
                                valid_in_chunk.append(q)
                            else:
                                print(f"Discarding invalid question: Subj({ai_subject}) Topic({ai_topic})")
                    
                    if valid_in_chunk:
                        all_questions.extend(valid_in_chunk)
                        generated_count += len(valid_in_chunk)
                        break 
                
            except Exception as e:
                print(f"Retry {retries+1}/{max_retries_per_chunk} for chunk: {e}")
            
            retries += 1
            if retries == max_retries_per_chunk:
                break
        
    if generated_count < num_questions:
        print(f"Warning: Only generated {generated_count}/{num_questions} due to persistent errors.")
        
    return all_questions[:num_questions]

def update_performance(user_answers, quiz_data, subject):
    data = load_data()
    score = 0
    total = len(quiz_data)
    
    if subject not in data["performance"]:
        data["performance"][subject] = {}
        
    current_test_results = []
    
    for i, q in enumerate(quiz_data):
        topic = q.get("topic", "General")
        if topic not in data["performance"][subject]:
            data["performance"][subject][topic] = {"attempted": 0, "correct": 0}
        
        is_correct = user_answers[i] == q["correct_answer"]
        data["performance"][subject][topic]["attempted"] += 1
        data["overall_stats"]["questions_attempted"] += 1
        
        if is_correct:
            score += 1
            data["performance"][subject][topic]["correct"] += 1
            data["overall_stats"]["total_correct"] += 1
        
        current_test_results.append({
            "question": q["question"],
            "user_answer": user_answers[i],
            "correct_answer": q["correct_answer"],
            "is_correct": is_correct,
            "topic": topic
        })

    data["overall_stats"]["tests_taken"] += 1
    data["history"].append({
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "subject": subject,
        "score": score,
        "total": total,
        "results": current_test_results
    })
    
    save_data(data)
    return score, total

def generate_revision_plan():
    data = load_data()
    days_left = get_days_remaining(data.get("exam_date", ""))
    strong, average, weak = classify_topics(data.get("performance", {}))
    
    plan = {
        "days_left": days_left,
        "exam": data.get("exam_name"),
        "priority_topics": weak,
        "maintenance_topics": strong,
        "schedule": []
    }
    
    if days_left == 0:
        plan["schedule"].append("Today is the day! Focus on meditation and calm review of key formulas.")
    else:
        # Simple allocation logic
        if weak:
            plan["schedule"].append(f"Phase 1 (Next {max(1, days_left//2)} days): Intensive reconstruction for topics like {', '.join(weak[:3])}")
        
        if average:
            plan["schedule"].append(f"Phase 2: Targeted practice on {', '.join(average[:3])}")
        
        plan["schedule"].append(f"Final Lap: Full-length mock tests for {data.get('exam_name')} and strategy refinement.")
        
    return plan
