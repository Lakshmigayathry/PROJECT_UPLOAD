# user.py - complete with retake quiz module (fixed)
import maskpass
from tabulate import tabulate
from datetime import datetime


# ================== USER ID GENERATOR ==================
def get_next_user_id(db):
    counter = db.counters.find_one_and_update(
        {"_id": "userid"},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )
    return str(counter["seq"]).zfill(4)  # 0001, 0002, etc.


# ================== REGISTER ==================
def register(db):
    print("=== Register ===")
    name = input("Name: ").strip()
    username = input("Username: ").strip()
    if db.users.find_one({"username": username}):
        print("Username exists.")
        return
    email = input("Email: ").strip()
    password = maskpass.askpass(prompt="Password: ", mask="*")

    user_id = get_next_user_id(db)

    user = {
        "_id": user_id,
        "name": name,
        "username": username,
        "email": email,
        "password": password,
        "approved": False,
        "created_at": datetime.utcnow(),
    }
    db.users.insert_one(user)
    print(f"Registered with User ID {user_id}. Waiting for admin approval.")


# ================== LOGIN ==================
def user_login(db):
    print("=== User Login ===")
    username = input("Username: ").strip()
    password = maskpass.askpass(prompt="Password: ", mask="*")
    u = db.users.find_one({"username": username, "password": password, "approved": True})
    if not u:
        print("Invalid credentials or not approved yet.")
        return None
    return u


# ================== MENU ==================
def user_menu(db, user):
    while True:
        print("\n=== USER MENU ===")
        print("1. Take quiz")
        print("2. View attempts")
        print("3. View resources")
        print("4. Submit feedback")
        print("5. Retake quiz")
        print("0. Logout")
        ch = input("Choice: ").strip()
        if ch == "1":
            from quiz import take_quiz_for_user
            take_quiz_for_user(db, user)
        elif ch == "2":
            view_attempts(db, user)
        elif ch == "3":
            view_learning_resources(db)
        elif ch == "4":
            submit_feedback(db, user)
        elif ch == "5":
            retake_quiz(db, user)
        elif ch == "0":
            break
        else:
            print("Invalid.")


# ================== VIEW ATTEMPTS ==================
def view_attempts(db, user):
    attempts = list(db.attempts.find({"user_id": user["_id"]}))
    if not attempts:
        print("No attempts yet.")
        return
    rows = []
    for a in attempts:
        rows.append([
            str(a.get("_id")),
            str(a.get("quiz_id")),
            a.get("score"),
            a.get("duration_seconds"),
            a.get("created_at"),
        ])
    print(tabulate(rows, headers=["_id", "quiz_id", "score", "duration", "when"]))


# ================== SUBMIT FEEDBACK ==================
def submit_feedback(db, user):
    quiz_id = input("Optional quiz ID (5 digits, or blank): ").strip() or None
    if quiz_id and len(quiz_id) != 5:
        print("Invalid quiz ID format. Ignored.")
        quiz_id = None

    text = input("Your feedback: ").strip()
    db.feedback.insert_one({
        "user_id": user["_id"],   # 4-digit user ID
        "quiz_id": quiz_id,       # 5-digit quiz ID or None
        "text": text,
        "created_at": datetime.utcnow(),
    })
    print("Thanks for feedback.")


# ================== VIEW RESOURCES ==================
def view_learning_resources(db):
    lang = input("Which language? ").strip()
    resources = list(db.resources.find({"language": lang}))
    if not resources:
        print("No resources found.")
    else:
        for r in resources:
            print("-", r.get("title"), r.get("url"))
def retake_quiz(db, user):
    quiz_id = input("Enter Quiz ID (5 digits) to retake: ").strip()
    if not quiz_id or len(quiz_id) != 5:
        print("Invalid quiz ID format.")
        return

    from quiz import take_quiz_for_user
    # quiz.py now handles retake limit and validation
    take_quiz_for_user(db, user, quiz_id=quiz_id, retake=True)


