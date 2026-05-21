"""
================================================================================
  data/seed_data.py — Sample Data for Demo
  Populates: Villages, Schools, Badges, Admin, Sample Quizzes & Questions
================================================================================
"""

from werkzeug.security import generate_password_hash


def seed_database():
    """Seeds the database with initial data. Safe to call multiple times."""
    from models import db, User, Student, Teacher, Village, School, Quiz, Question, Badge, Recommendation

    # ── Guard: Only seed if empty ───────────────
    if Village.query.count() > 0:
        return  # Already seeded

    print("🌱 Seeding database with sample data...")

    # ── Villages ────────────────────────────────
    villages = [
        Village(name='Hunsur',       district='Mysuru',    state='Karnataka'),
        Village(name='Piriyapatna',  district='Mysuru',    state='Karnataka'),
        Village(name='Heggadadevankote', district='Mysuru', state='Karnataka'),
        Village(name='Varuna',       district='Mysuru',    state='Karnataka'),
    ]
    db.session.add_all(villages)
    db.session.flush()

    # ── Schools ─────────────────────────────────
    schools = [
        School(name='Govt. High School Hunsur',       village_id=villages[0].id, medium='Kannada'),
        School(name='Govt. High School Piriyapatna',  village_id=villages[1].id, medium='Kannada'),
        School(name='Zilla Panchayat High School',    village_id=villages[2].id, medium='Kannada'),
        School(name='Varuna Composite School',        village_id=villages[3].id, medium='English'),
    ]
    db.session.add_all(schools)
    db.session.flush()

    # ── Badges ──────────────────────────────────
    badges = [
        Badge(name='First Step',     icon='🎯', description='Complete your first quiz!',         xp_reward=50,  coin_reward=10),
        Badge(name='Quiz Explorer',  icon='🗺️', description='Complete 10 quizzes.',              xp_reward=100, coin_reward=20),
        Badge(name='Quiz Champion',  icon='🏆', description='Complete 25 quizzes.',              xp_reward=200, coin_reward=50),
        Badge(name='Academic Star',  icon='⭐', description='Achieve average score above 90%.',  xp_reward=300, coin_reward=75),
        Badge(name='High Achiever',  icon='🚀', description='Achieve average score above 75%.',  xp_reward=150, coin_reward=30),
        Badge(name='Week Warrior',   icon='🔥', description='Maintain 7-day streak.',            xp_reward=100, coin_reward=25),
        Badge(name='Monthly Master', icon='👑', description='Maintain 30-day streak.',           xp_reward=500, coin_reward=100),
        Badge(name='Perfect Score',  icon='💯', description='Get 100% on any quiz.',             xp_reward=250, coin_reward=60),
    ]
    db.session.add_all(badges)
    db.session.flush()

    # ── Admin User ───────────────────────────────
    if not User.query.filter_by(email='admin@rurallearn.in').first():
        admin = User(
            name     = 'Platform Admin',
            email    = 'admin@rurallearn.in',
            password = generate_password_hash('admin123'),
            role     = 'admin',
        )
        db.session.add(admin)

    # ── Demo Teacher ─────────────────────────────
    teacher_user = None
    if not User.query.filter_by(email='teacher@rurallearn.in').first():
        teacher_user = User(
            name     = 'Rajesh Kumar',
            email    = 'teacher@rurallearn.in',
            password = generate_password_hash('teacher123'),
            role     = 'teacher',
        )
        db.session.add(teacher_user)
        db.session.flush()

        from models import Teacher
        teacher = Teacher(
            user_id   = teacher_user.id,
            school_id = schools[0].id,
            subject   = 'Math',
            verified  = True,
        )
        db.session.add(teacher)
        db.session.flush()

    # ── Demo Student ─────────────────────────────
    student_user = None
    if not User.query.filter_by(email='student@rurallearn.in').first():
        student_user = User(
            name     = 'Priya Devi',
            email    = 'student@rurallearn.in',
            password = generate_password_hash('student123'),
            role     = 'student',
        )
        db.session.add(student_user)
        db.session.flush()

        from models import Student
        student = Student(
            user_id   = student_user.id,
            school_id = schools[0].id,
            grade     = '8',
            coins     = 150,
            xp        = 420,
            level     = 1,
            streak    = 5,
        )
        db.session.add(student)

    db.session.flush()

    # ── Sample Quizzes & Questions ────────────────
    _create_sample_quizzes(db)

    db.session.commit()
    print("✅ Database seeded successfully!")
    print("   🔑 Admin:   admin@rurallearn.in / admin123")
    print("   👩‍🏫 Teacher: teacher@rurallearn.in / teacher123")
    print("   🎓 Student: student@rurallearn.in / student123")


def _create_sample_quizzes(db):
    from models import Quiz, Question, Teacher

    teacher = Teacher.query.first()
    teacher_id = teacher.id if teacher else None

    # ── MATH QUIZ (Easy) ─────────────────────────
    q1 = Quiz(title='Basic Mathematics', subject='Math', difficulty='easy', grade='6',
               teacher_id=teacher_id, time_limit=600)
    db.session.add(q1)
    db.session.flush()

    math_easy = [
        ('What is 12 × 8?', '96', '84', '108', '72', 'A', 'Multiplication: 12 × 8 = 96', 'Multiplication'),
        ('What is 144 ÷ 12?', '12', '14', '10', '16', 'A', 'Division: 144 ÷ 12 = 12', 'Division'),
        ('What is the value of π (pi) approximately?', '3.14', '2.71', '1.41', '1.73', 'A', 'Pi ≈ 3.14159...', 'Constants'),
        ('What is 25% of 200?', '50', '40', '25', '75', 'A', '25% = 25/100 × 200 = 50', 'Percentages'),
        ('What is the area of a square with side 7cm?', '49 cm²', '28 cm²', '14 cm²', '56 cm²', 'A', 'Area = side² = 7² = 49 cm²', 'Geometry'),
    ]
    for t, a, b, c, d, ans, exp, topic in math_easy:
        db.session.add(Question(quiz_id=q1.id, text=t, option_a=a, option_b=b, option_c=c, option_d=d,
                                 correct_ans=ans, explanation=exp, topic=topic))

    # ── SCIENCE QUIZ (Medium) ────────────────────
    q2 = Quiz(title='General Science - Class 8', subject='Science', difficulty='medium', grade='8',
               teacher_id=teacher_id, time_limit=600)
    db.session.add(q2)
    db.session.flush()

    science = [
        ('What is the chemical symbol for water?', 'H₂O', 'CO₂', 'O₂', 'H₂SO₄', 'A', 'Water is H₂O — 2 hydrogen + 1 oxygen.', 'Chemistry'),
        ('Which organ pumps blood in our body?', 'Heart', 'Lungs', 'Liver', 'Kidney', 'A', 'The heart pumps blood throughout the body.', 'Biology'),
        ('What is the powerhouse of the cell?', 'Mitochondria', 'Nucleus', 'Ribosome', 'Cell Wall', 'A', 'Mitochondria produce ATP (energy) for cells.', 'Biology'),
        ('Which planet is closest to the Sun?', 'Mercury', 'Venus', 'Earth', 'Mars', 'A', 'Mercury is the first planet from the Sun.', 'Space'),
        ('What is photosynthesis?', 'Making food using sunlight', 'Breaking food for energy', 'Breathing process', 'Blood circulation', 'A', 'Plants use sunlight + CO₂ + water to make food.', 'Biology'),
    ]
    for t, a, b, c, d, ans, exp, topic in science:
        db.session.add(Question(quiz_id=q2.id, text=t, option_a=a, option_b=b, option_c=c, option_d=d,
                                 correct_ans=ans, explanation=exp, topic=topic))

    # ── ENGLISH QUIZ (Easy) ──────────────────────
    q3 = Quiz(title='English Grammar Basics', subject='English', difficulty='easy', grade='7',
               teacher_id=teacher_id, time_limit=480)
    db.session.add(q3)
    db.session.flush()

    english = [
        ('Which of these is a noun?', 'Mountain', 'Run', 'Beautiful', 'Quickly', 'A', 'A noun is a naming word. Mountain is a place.', 'Nouns'),
        ('Select the correct sentence:', 'She goes to school daily.', 'She go to school daily.', 'She going to school daily.', 'She gone to school daily.', 'A', 'Use "goes" with third person singular (she/he/it).', 'Grammar'),
        ('What is the plural of "child"?', 'Children', 'Childs', 'Childrens', 'Child', 'A', 'Child → Children (irregular plural)', 'Plurals'),
        ('Identify the adjective: "The red car is fast."', 'Red', 'Car', 'Fast', 'The', 'A', 'Red describes the car, so it is an adjective.', 'Adjectives'),
        ('What does the word "benevolent" mean?', 'Kind and generous', 'Angry', 'Brave', 'Clever', 'A', 'Benevolent means well-meaning and kind.', 'Vocabulary'),
    ]
    for t, a, b, c, d, ans, exp, topic in english:
        db.session.add(Question(quiz_id=q3.id, text=t, option_a=a, option_b=b, option_c=c, option_d=d,
                                 correct_ans=ans, explanation=exp, topic=topic))

    # ── LOGICAL REASONING (Medium) ───────────────
    q4 = Quiz(title='Logical Reasoning & Aptitude', subject='Reasoning', difficulty='medium', grade='9',
               teacher_id=teacher_id, time_limit=720)
    db.session.add(q4)
    db.session.flush()

    reasoning = [
        ('Find the next number: 2, 4, 8, 16, __', '32', '24', '28', '20', 'A', 'Each number doubles. 16 × 2 = 32.', 'Number Series'),
        ('If MANGO = 13+1+14+7+15 = 50, what is APPLE?', '50', '51', '52', '53', 'A', 'A+P+P+L+E = 1+16+16+12+5 = 50', 'Coding'),
        ('A train travels 60 km in 1 hour. How far in 2.5 hours?', '150 km', '120 km', '180 km', '100 km', 'A', 'Distance = Speed × Time = 60 × 2.5 = 150 km', 'Speed-Distance'),
        ('Which shape has 6 faces?', 'Cube', 'Pyramid', 'Sphere', 'Cylinder', 'A', 'A cube has 6 square faces.', 'Spatial Reasoning'),
        ('Odd one out: Dog, Cat, Rose, Elephant', 'Rose', 'Dog', 'Cat', 'Elephant', 'A', 'Rose is a plant; others are animals.', 'Classification'),
    ]
    for t, a, b, c, d, ans, exp, topic in reasoning:
        db.session.add(Question(quiz_id=q4.id, text=t, option_a=a, option_b=b, option_c=c, option_d=d,
                                 correct_ans=ans, explanation=exp, topic=topic))

    # ── DIGITAL LITERACY (Easy) ──────────────────
    q5 = Quiz(title='Digital Literacy & Computer Basics', subject='Digital', difficulty='easy', grade='6',
               teacher_id=teacher_id, time_limit=480)
    db.session.add(q5)
    db.session.flush()

    digital = [
        ('What does CPU stand for?', 'Central Processing Unit', 'Computer Power Unit', 'Central Power Unit', 'Control Processing Unit', 'A', 'CPU = Central Processing Unit — the "brain" of computer.', 'Hardware'),
        ('Which of these is a search engine?', 'Google', 'WhatsApp', 'Microsoft Word', 'Instagram', 'A', 'Google is used to search the internet.', 'Internet'),
        ('What is the full form of WWW?', 'World Wide Web', 'Wide World Web', 'Web Wide World', 'World Web Wide', 'A', 'WWW = World Wide Web, invented by Tim Berners-Lee.', 'Internet'),
        ('Which key combination is used to copy text?', 'Ctrl+C', 'Ctrl+V', 'Ctrl+X', 'Ctrl+Z', 'A', 'Ctrl+C copies selected text to clipboard.', 'Keyboard Shortcuts'),
        ('What is a strong password?', 'Raj@2024#Secure', 'password', '123456', 'myname', 'A', 'Strong passwords use uppercase, numbers, and symbols.', 'Cybersecurity'),
    ]
    for t, a, b, c, d, ans, exp, topic in digital:
        db.session.add(Question(quiz_id=q5.id, text=t, option_a=a, option_b=b, option_c=c, option_d=d,
                                 correct_ans=ans, explanation=exp, topic=topic))

    # ── HARD MATH QUIZ ────────────────────────────
    q6 = Quiz(title='Advanced Mathematics - Class 10', subject='Math', difficulty='hard', grade='10',
               teacher_id=teacher_id, time_limit=900)
    db.session.add(q6)
    db.session.flush()

    math_hard = [
        ('Solve: x² - 5x + 6 = 0', 'x = 2 or x = 3', 'x = 1 or x = 6', 'x = -2 or x = -3', 'x = 2 or x = -3', 'A', 'Factor: (x-2)(x-3) = 0 → x = 2 or 3', 'Algebra'),
        ('What is sin(90°)?', '1', '0', '√2/2', '√3/2', 'A', 'sin(90°) = 1 (fundamental trigonometry value)', 'Trigonometry'),
        ('The LCM of 12 and 18 is:', '36', '6', '24', '72', 'A', 'LCM(12,18) = 36 (smallest common multiple)', 'Number Theory'),
        ('If a triangle has angles 60°, 60°, 60°, it is:', 'Equilateral', 'Isosceles', 'Scalene', 'Right-angled', 'A', 'All three equal angles = Equilateral triangle.', 'Geometry'),
        ('Simplify: (2³ × 2⁴)', '2⁷ = 128', '2¹² = 4096', '2⁷ = 256', '4⁷', 'A', 'aᵐ × aⁿ = aᵐ⁺ⁿ → 2³⁺⁴ = 2⁷ = 128', 'Exponents'),
    ]
    for t, a, b, c, d, ans, exp, topic in math_hard:
        db.session.add(Question(quiz_id=q6.id, text=t, option_a=a, option_b=b, option_c=c, option_d=d,
                                 correct_ans=ans, explanation=exp, topic=topic))

    print("   📚 6 sample quizzes with 30 questions created.")
