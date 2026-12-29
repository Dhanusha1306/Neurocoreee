import os
from datetime import datetime 
from openai import OpenAI  
from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from flask_sqlalchemy import SQLAlchemy 
from werkzeug.utils import secure_filename
import random
import re

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# --- 1. CONFIGURATION & DATABASE ---
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///neuro_core.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 📋 Database Models
class Caregiver(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    individuals = db.relationship('Individual', backref='caregiver', lazy=True)

class Individual(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    user_id_name = db.Column(db.String(100), unique=True, nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    mobile = db.Column(db.String(20))
    password = db.Column(db.String(100))
    # Intha column-ai kandippa add pannunga
    registered_at = db.Column(db.DateTime, default=datetime.utcnow) 
    caregiver_id = db.Column(db.Integer, db.ForeignKey('caregiver.id'), nullable=True)

class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    individual_id = db.Column(db.Integer, db.ForeignKey('individual.id'), nullable=False)
    activity_type = db.Column(db.String(100))
    details = db.Column(db.String(500))
    score = db.Column(db.Integer)
    duration_minutes = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- 2. AUTOMATIC TRACKING LOGIC ---
# Disabled: ActivityLog structure changed to track individual activities
# @app.before_request
# def auto_log_activity():
#     if request.endpoint and 'static' not in request.endpoint:
#         tracked_routes = ['motor_disorder', 'communication', 'learning_hub', 'visual_schedule', 'calm_space']
#         if request.endpoint in tracked_routes:
#             try:
#                 pass
#             except Exception as e:
#                 print(f"Logging Error: {e}")

# --- 3. MAIN ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/test')
def test():
    return "App is working!"

# ✅ FIXED: Register pannuna Disorder Selection-ku pogum
@app.route('/register_individual', methods=['GET', 'POST'])
def register_individual():
    # 1. Variable-ai GET request-kaaga define panrom
    preselected_disorder = request.args.get('disorder', '') 
    
    if request.method == 'POST':
        # Form-la irunthu puthu details-ai edukirom
        name = request.form.get('name')
        user_id_name = request.form.get('userid')
        age = request.form.get('age')
        gender = request.form.get('gender')
        mobile = request.form.get('mobile')
        password = request.form.get('password')
        
        # Caregiver ID-ai session-la irunthu edukirom
        caregiver_id = session.get('caregiver_id')
        
        # Individual object-ai create panrom
        # MUKKIYAM: Unga Individual model-la intha fields ellam irukanum!
        individual = Individual(
            name=name, 
            user_id_name=user_id_name,
            age=age,
            gender=gender,
            mobile=mobile,
            password=password,
            caregiver_id=caregiver_id
        )
        
        try:
            db.session.add(individual)
            db.session.commit()
            
            # SUCCESS: Store name in session too for easier access
            session['individual_id'] = individual.id
            session['name'] = individual.name
            
            # Use redirect to finalize session and update URL
            return redirect(url_for('disorder_selection')) 
            
        except Exception as e:
            db.session.rollback()
            # Database-la 'IntegrityError' (caregiver_id prachana) varaama irukka 
            # model-la nullable=True panni irukanum.
            return f"Error: {e}"

    # First time page load aagum pothu (GET) register form-ai kaatum
    return render_template('register_individual.html', preselected_disorder=preselected_disorder)

@app.route('/caregiver_login', methods=['GET', 'POST'])
def caregiver_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        caregiver = Caregiver.query.filter_by(email=email, password=password).first()
        if caregiver:
            session['caregiver_id'] = caregiver.id
            session['caregiver_name'] = caregiver.name
            return redirect(url_for('caregiver_dashboard'))
        else:
            # If no caregivers exist, create demo caregiver
            caregiver_count = Caregiver.query.count()
            if caregiver_count == 0 and email == "caregiver@neurocore.com" and password == "password123":
                # Create demo caregiver
                demo_caregiver = Caregiver(
                    name="John Doe",
                    email="caregiver@neurocore.com",
                    password="password123",
                    phone="9876543210"
                )
                db.session.add(demo_caregiver)
                db.session.commit()
                
                session['caregiver_id'] = demo_caregiver.id
                session['caregiver_name'] = demo_caregiver.name
                return redirect(url_for('caregiver_dashboard'))
            
            return render_template('caregiver_login.html', error='Invalid credentials')
    return render_template('caregiver_login.html')

@app.route('/claim_individual/<int:individual_id>', methods=['POST'])
def claim_individual(individual_id):
    if 'caregiver_id' not in session:
        return redirect(url_for('caregiver_login'))
    
    caregiver_id = session['caregiver_id']
    individual = Individual.query.get_or_404(individual_id)
    
    # Only allow claiming if individual has no caregiver
    if individual.caregiver_id is None:
        individual.caregiver_id = caregiver_id
        db.session.commit()
    
    return redirect(url_for('caregiver_dashboard'))


@app.route('/caregiver_register', methods=['GET', 'POST'])
def caregiver_register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone', '')
        
        # Check if email already exists
        existing = Caregiver.query.filter_by(email=email).first()
        if existing:
            return render_template('caregiver_login.html', error='Email already registered. Please login.')
        
        caregiver = Caregiver(name=name, email=email, password=password, phone=phone)
        db.session.add(caregiver)
        db.session.commit()
        
        session['caregiver_id'] = caregiver.id
        session['caregiver_name'] = caregiver.name
        return redirect(url_for('caregiver_dashboard'))
    return render_template('caregiver_login.html')

@app.route('/caregiver_dashboard')
def caregiver_dashboard():
    if 'caregiver_id' not in session:
        return redirect(url_for('caregiver_login'))
    
    caregiver_id = session['caregiver_id']
    individuals = Individual.query.filter_by(caregiver_id=caregiver_id).all()
    
    # Get all activities for each individual
    activities_data = {}
    for individual in individuals:
        activities = ActivityLog.query.filter_by(individual_id=individual.id).order_by(ActivityLog.timestamp.desc()).all()
        activities_data[individual.id] = activities
    
    # Get unassigned individuals that can be claimed
    unassigned_individuals = Individual.query.filter_by(caregiver_id=None).all()
    
    return render_template('caregiver_dashboard.html', 
                         individuals=individuals, 
                         activities_data=activities_data,
                         unassigned_individuals=unassigned_individuals)

@app.route('/get_current_user')
def get_current_user():
    """Get current user info for activity logging"""
    individual_id = session.get('individual_id')
    if individual_id:
        individual = Individual.query.get(individual_id)
        if individual:
            return jsonify({
                "individual_id": individual.id,
                "name": individual.name,
                "disorder_type": individual.disorder_type
            })
    return jsonify({"error": "No user session"}), 401

@app.route('/create_anonymous_user', methods=['POST'])
def create_anonymous_user():
    """Create anonymous user for activity logging"""
    data = request.json
    disorder_type = data.get('disorder_type', 'anonymous')
    
    # Check if anonymous user already exists in session
    if 'anonymous_id' in session:
        individual = Individual.query.get(session['anonymous_id'])
        if individual:
            return jsonify({
                "individual_id": individual.id,
                "name": individual.name,
                "disorder_type": individual.disorder_type
            })
    
    # Get or create default caregiver for anonymous users
    default_caregiver = Caregiver.query.filter_by(email='anonymous@system.local').first()
    if not default_caregiver:
        default_caregiver = Caregiver(
            name='System Anonymous',
            email='anonymous@system.local',
            password='system_generated'
        )
        db.session.add(default_caregiver)
        db.session.commit()
    
    # Create new anonymous user
    anonymous_name = f"Anonymous User {Individual.query.count() + 1}"
    anonymous_user = Individual(
        name=anonymous_name,
        disorder_type=disorder_type,
        caregiver_id=default_caregiver.id
    )
    db.session.add(anonymous_user)
    db.session.commit()
    
    # Store in session
    session['individual_id'] = anonymous_user.id
    session['anonymous_id'] = anonymous_user.id
    
    return jsonify({
        "individual_id": anonymous_user.id,
        "name": anonymous_user.name,
        "disorder_type": anonymous_user.disorder_type
    })

@app.route('/log_activity', methods=['POST'])
def log_activity():
    """Log activity from frontend"""
    data = request.json
    individual_id = data.get('individual_id')
    activity_type = data.get('activity_type')  # Quiz, Video, AI Chat, etc.
    details = data.get('details')
    score = data.get('score')
    duration_minutes = data.get('duration_minutes')
    
    if individual_id:
        activity = ActivityLog(
            individual_id=individual_id,
            activity_type=activity_type,
            details=details,
            score=score,
            duration_minutes=duration_minutes
        )
        db.session.add(activity)
        db.session.commit()
        return jsonify({"success": True})
    return jsonify({"success": False})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_id = request.form.get('userid') or request.form.get('email')  # Multi-page compatibility
        password = request.form.get('password')
        
        # Check if it's an individual
        user = Individual.query.filter_by(user_id_name=user_id, password=password).first()
        if user:
            session['individual_id'] = user.id
            session['name'] = user.name
            return redirect(url_for('disorder_selection'))
            
        # Fallback to general username for generic login
        session['name'] = user_id
        session['username'] = user_id
        return redirect(url_for('disorder_selection'))
        
    return render_template('login.html')

@app.route('/disorder_selection')
def disorder_selection():
    return render_template('disorder_selection.html')

@app.route('/hospital_assistant')
def hospital_assistant():
    return render_template('hospital_assistant.html')

@app.route('/autism_hub')
def autism_hub():
    return render_template('autism_hub.html')

@app.route('/adhd_hub')
def adhd_hub():
    # Inga 'adhd_hub.html' file name correct-aa irukanum
    return render_template('adhd_hub.html')

@app.route('/ecommerce')
def ecommerce():
    # Priority: Explicit name > caregiver name > username
    current_user_name = session.get('name') or session.get('caregiver_name') or session.get('username')
    
    # If name is missing but ID exists, fetch from DB
    if not current_user_name:
        individual_id = session.get('individual_id')
        if individual_id:
            try:
                # Force int casting just in case it's stored as a string
                individual = Individual.query.get(int(individual_id))
                if individual:
                    current_user_name = individual.name
                    session['name'] = individual.name # Cache it back
            except (ValueError, TypeError):
                pass
            
    return render_template('ecommerce.html', current_user_name=current_user_name)

@app.route('/food_guide')
def food_guide():
    return render_template('food_guide.html')

# Intellectual Disability Hub-ku poga
# Intellectual Disability Hub-ku poga
@app.route('/intellectual_disability_hub')
def intellectual_disability_hub():
    # Ithu unga 'id_hub.html' (Cognitive Fuel Hub) page-ai kaatum
    return render_template('id_hub.html')

# ADHD Food Guide-ku poga
@app.route('/adhd_food')
def adhd_food():
    return render_template('adhd_food.html')

# Intellectual Disability Route

# Learning Disability Route
@app.route('/learning_disability')
def learning_disability():
    return render_template('learning_disability.html') # Ithula namma sethu vacha Dyslexia logic irukanum


# 🩺 Route for Hospital Assistant
# This matches the 'doctor_search' endpoint used in your HTML
@app.route('/doctor_search')
def doctor_search():
    return render_template('hospital_assistant.html')

# 🍎 Route for Focus Food Data
# Provides both 'Good Foods' and 'Things to Avoid'
# Route to provide cognitive food and avoidance data
@app.route('/get_focus_food')
def get_focus_food():
    # Data tailored for Specific Learning Disability support
    data = {
        "recommendations": [
            {"item": "Walnuts", "note": "High in DHA to improve cognitive performance."},
            {"item": "Blueberries", "note": "Rich in antioxidants that protect brain cells."},
            {"item": "Green Tea", "note": "Contains L-theanine for steady focus."}
        ],
        "avoid": [
            {"item": "High-Fructose Corn Syrup", "note": "Can lead to brain fog and lethargy."},
            {"item": "Artificial Preservatives", "note": "May trigger sensitivity and restlessness."},
            {"item": "Excessive Caffeine", "note": "Causes anxiety spikes and poor sleep quality."}
        ]
    }
    return data


# Route for Communication Disorder Hub
@app.route('/communication_disorder')
def communication_disorder():
    # Make sure your file name is exactly 'communication_disorder.html'
    return render_template('communication_disorder.html')


# Route for Motor Disorder Support Hub
@app.route('/motor_disorder')
def motor_disorder():
    # Make sure your file is named 'motor_disorder.html' inside the templates folder
    return render_template('motor_disorder.html')

@app.route('/visual_schedule')
def visual_schedule():
    # Renders the Visual Schedule Board
    return render_template('visual_schedule.html')

@app.route('/community')
def community():
    # 'community_hub.html' unga templates folder-kulla kandaipa irukanum
    return render_template('community_hub.html')

@app.route('/chat')
def chat():
    return render_template('chat.html')

# Intha route thaan unga AI API model-a call pannanum
@app.route('/get_response', methods=['POST'])
def get_response():
    user_input = request.json.get('message')
    try:
        completion = client.chat.completions.create(
            extra_headers={"HTTP-Referer": "http://localhost:5000", "X-Title": "Neuro Core"},
            model="openai/gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional medical assistant specialized in Neuro Care."},
                {"role": "user", "content": user_input}
            ]
        )
        ai_response = completion.choices[0].message.content
        try:
            new_log = ActivityLog(activity_type="AI Chat", details=f"Asked: {user_input[:50]}...")
            db.session.add(new_log)
            db.session.commit()
        except Exception:
            pass
        return jsonify({"reply": ai_response})
    except Exception as e:
        print(f"AI chat error: {e}")
        return jsonify({"reply": "AI connection error! Please try again later."})

@app.route('/fix_sentence', methods=['POST'])
def fix_sentence():
    data = request.get_json()
    user_text = data.get('text', '')

    if not user_text:
        return jsonify({'fixed_text': '', 'improvement': ''})

    try:
        # Prompt-ai ippo improve pannirukom
        completion = client.chat.completions.create(
            extra_headers={"HTTP-Referer": "http://localhost:5000", "X-Title": "Neuro Core"},
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "system", 
                    "content": (
                        "You are a helpful AI for students with learning disabilities. "
                        "When a user provides a sentence: "
                        "1. Correct grammar/spelling. "
                        "2. If the sentence is too simple (like 'I was angry'), suggest a better version with descriptive words (like 'I felt frustrated and upset'). "
                        "Return the result in this format: [Fixed Sentence] | [Brief explanation or improvement tip]"
                    )
                },
                {"role": "user", "content": user_text}
            ]
        )
        
        full_response = completion.choices[0].message.content.strip()
        
        # Response-ai split panrom (Sentence and Tip)
        if "|" in full_response:
            fixed, tip = full_response.split("|")
        else:
            fixed = full_response
            tip = "Great job! Your sentence is now grammatically correct."

        return jsonify({
            'fixed_text': fixed.strip(),
            'improvement': tip.strip()
        })
    
    except Exception as e:
        print(f"Grammar Fix Error: {e}")
        return jsonify({'fixed_text': 'Sorry, could not fix at the moment.'}), 500       
@app.route('/save_routine', methods=['POST'])
def save_routine():
    if request.method == 'POST':
        task_name = request.form.get('task_name')
        if task_name:
            new_log = ActivityLog(activity_type="Routine", details=f"Added new task: {task_name}")
            db.session.add(new_log)
            db.session.commit()
        return redirect(url_for('visual_schedule'))

@app.route('/ask_ai', methods=['POST'])
def ask_ai():
    data = request.json
    user_input = data.get("message", "").lower().strip()
    individual_id = session.get('individual_id')
    
    # ➕ Local Math Solver Fallback (Great for Dyscalculia)
    # 1. First, clean the input to extract only the math part
    # Replace common word-based operators and math symbols
    proc_input = user_input.replace('x', '*').replace('multiplied by', '*').replace('times', '*')
    proc_input = proc_input.replace('divided by', '/').replace('÷', '/')
    proc_input = proc_input.replace('plus', '+').replace('minus', '-')
    
    # Remove all letters and special characters that aren't part of a math expression
    clean_math = re.sub(r'[^0-9\+\-\*\/\(\)\.\s]', '', proc_input).strip()
    
    # 2. Check if we have a valid math expression left
    math_pattern = r'^[\d\s\+\-\*\/\(\)\.]+$'
    if re.match(math_pattern, clean_math) and any(c.isdigit() for c in clean_math):
        try:
            # Safe evaluation for basic arithmetic
            result = eval(clean_math, {"__builtins__": None}, {})
            # Format the output clearly for Dyscalculia users
            local_response = f"Formula Result: {clean_math} = {result}\n\n**Steps:**\n1. Breakdown: {clean_math}\n2. Calculation completed successfully.\n3. The final answer is {result}."
            return jsonify({"response": local_response})
        except Exception:
            pass # Fallback to AI if local eval fails

    try:
        completion = client.chat.completions.create(
            extra_headers={"HTTP-Referer": "http://localhost:5000", "X-Title": "Neuro Core"},
            model="openai/gpt-4o-mini", 
            messages=[
                {"role": "system", "content": "You are a professional medical assistant specialized in Neuro Care. Help users with learning disabilities (Dyslexia, Dysgraphia, Dyscalculia) with simple, clear steps."},
                {"role": "user", "content": user_input}
            ]
        )
        ai_response = completion.choices[0].message.content
        
        if individual_id:
            new_log = ActivityLog(
                individual_id=individual_id,
                activity_type="AI Chat", 
                details=f"Asked: {user_input[:100]}..."
            )
            db.session.add(new_log)
            db.session.commit()
        
        return jsonify({"response": ai_response})
    except Exception as e:
        print(f"AI Error: {e}")
        # Professional fallback message
        fallback = "I'm having trouble connecting to my brain right now, but I can help with simple math! Try typing just the numbers (e.g., 25 + 75)."
        return jsonify({"response": fallback})

# --- 4. NEWS & LOGGING API ---

@app.route('/get_live_news')
def get_live_news():
    news_list = [
        {"title": "FDA Approves ADHD Daily Patch", "source": "Medical News Today", "date": "March 2026", "tag": "Medical"},
        {"title": "AI Filters for Autism", "source": "Neuro Science Daily", "date": "March 2026", "tag": "Innovation"}
    ]
    return jsonify({"news": news_list})

# --- 5. PAGE NAVIGATION ROUTES ---

# @app.route('/motor_disorder')
# def motor_disorder(): return render_template('motor_disorder.html')

# @app.route('/communication_disorder')
# def communication_disorder(): return render_template('communication_disorder.html')

@app.route('/learning_hub')
def learning_hub(): return render_template('learning_hub.html')

@app.route('/caregiver')
def caregiver():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    return render_template('caregiver.html', logs=logs)

@app.route('/calm_space')
def calm_space(): return render_template('calm_space.html')

# @app.route('/hospital')
# def hospital(): return render_template('hospital_assistant.html')



@app.route('/communication')
def communication(): return render_template('communication_disorder.html')

if __name__ == '__main__':
    app.run(debug=True)




