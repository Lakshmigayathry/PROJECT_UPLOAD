import maskpass
from datetime import datetime
from tabulate import tabulate
from bson import ObjectId   # For MongoDB _id handling
from main import get_next_quiz_id  # import your quiz ID generator

ADMIN_CREDENTIALS = {"username": "admin", "password": "admin123"}


# ================= LOGIN =================
def admin_login():
    print("=== Admin Login ===")
    username = input("Username: ").strip()
    password = maskpass.askpass(prompt="Password: ", mask="*")
    return (
        username == ADMIN_CREDENTIALS["username"]
        and password == ADMIN_CREDENTIALS["password"]
    )


# ================= MAIN ADMIN MENU =================
def admin_menu(db):
    while True:
        print("\n=== ADMIN MENU ===")
        print("1. Manage Users")
        print("2. Manage Quizzes")
        print("3. View Attempts / Analytics")
        print("4. Manage Resources")
        print("5. Configurations")
        print("6. View Feedback")
        print("7. Malpractice Detection")
        print("0. Back")
        ch = input("Choice: ").strip()
        if ch == "1":
            manage_users(db)
        elif ch == "2":
            manage_quizzes(db)
        elif ch == "3":
            view_attempts_stats(db)
        elif ch == "4":
            manage_resources(db)
        elif ch == "5":
            manage_config(db)
        elif ch == "6":
            view_feedback(db)
        elif ch == "7":
            detect_malpractice(db)
        elif ch == "0":
            break
        else:
            print("Invalid choice.")


# ================= USERS =================
def manage_users(db):
    while True:
        print("\n-- Manage Users --")
        print("1. List users")
        print("2. Approve user")
        print("3. Delete user")
        print("0. Back")
        c = input("Choose: ").strip()
        if c == "1":
            users = list(db.users.find({}))
            if not users:
                print("No users found.")
                continue
            rows = [
                [str(u.get("_id")), u.get("name"), u.get("username"), u.get("approved", False)]
                for u in users
            ]
            print(tabulate(rows, headers=["user_id", "name", "username", "approved"]))
        elif c == "2":
            uid = input("User _id to approve: ").strip()
            try:
                result = db.users.update_one(
                    {"_id": ObjectId(uid)}, {"$set": {"approved": True}}
                )
            except:
                result = db.users.update_one(
                    {"_id": uid}, {"$set": {"approved": True}}
                )
            print("Approved (if existed).")
        elif c == "3":
            uid = input("User _id to delete: ").strip()
            try:
                db.users.delete_one({"_id": ObjectId(uid)})
            except:
                db.users.delete_one({"_id": uid})
            print("Deleted (if existed).")
        elif c == "0":
            break
        else:
            print("Invalid choice.")


# ================= QUIZZES =================
def manage_quizzes(db):
    while True:
        print("\n-- Manage Quizzes --")
        print("1. List quizzes")
        print("2. Create quiz")
        print("3. Edit quiz")
        print("4. Delete quiz")
        print("0. Back")
        c = input("Choose: ").strip()
        if c == "1":
            list_quizzes(db)
        elif c == "2":
            quiz_id = get_next_quiz_id(db)
            create_quiz(db, quiz_id)
        elif c == "3":
            edit_quiz(db)
        elif c == "4":
            delete_quiz(db)
        elif c == "0":
            break
        else:
            print("Invalid choice.")


def list_quizzes(db):
    qs = list(db.quizzes.find({}))
    if not qs:
        print("No quizzes available.")
        return
    rows = []
    for q in qs:
        rows.append([
            str(q.get("_id")),
            q.get("title"),
            q.get("language"),
            q.get("difficulty"),
            len(q.get("questions", [])),
            q.get("time_limit", 0)
        ])
    print(tabulate(rows, headers=["quiz_id", "title", "language", "difficulty", "#questions", "time_limit"]))


def create_quiz(db, quiz_id):
    language = input("Language: ").strip()
    if not language:
        print("Language is required.")
        return

    title = input("Title: ").strip()
    if not title:
        print("Title is required.")
        return

    difficulty = input("Difficulty (easy/medium/hard): ").strip().lower() or "medium"
    if difficulty not in ["easy", "medium", "hard"]:
        print("Invalid difficulty, defaulting to 'medium'.")
        difficulty = "medium"

    try:
        time_limit = int(input("Time limit in seconds (0 for none): ").strip() or 0)
    except Exception:
        time_limit = 0

    questions = []
    print("Enter questions. Type 'done' when finished.")
    while True:
        q = input("Question text (or 'done'): ").strip()
        if q.lower() == "done":
            break
        if not q:
            print("Question cannot be empty.")
            continue

        choices = [c.strip() for c in input("Comma-separated choices: ").split(",") if c.strip()]
        if not choices:
            print("At least one choice required.")
            continue

        ans = input("Correct answer (enter exact text or 0-based index): ").strip()
        answer_index = None
        if ans.isdigit():
            idx = int(ans)
            if 0 <= idx < len(choices):
                answer_index = idx
        elif ans in choices:
            answer_index = choices.index(ans)
        if answer_index is None:
            print("Invalid correct answer, defaulting to first choice.")
            answer_index = 0

        try:
            points = int(input("Points for this question (default 1): ").strip() or 1)
        except Exception:
            points = 1

        questions.append({
            "q": q,
            "choices": choices,
            "answer": answer_index,
            "points": points,
        })

    if not questions:
        print("Quiz must have at least one question.")
        return

    quiz = {
        "_id": quiz_id,
        "language": language,
        "title": title,
        "difficulty": difficulty,
        "time_limit": time_limit,
        "questions": questions,
        "created_at": datetime.utcnow(),
    }
    db.quizzes.insert_one(quiz)
    print("Quiz created with ID:", quiz_id)


def edit_quiz(db):
    list_quizzes(db)
    qid = input("Enter quiz ID to edit: ").strip()
    q = db.quizzes.find_one({"_id": qid})
    if not q:
        print("Quiz not found.")
        return

    print("Leave fields blank to keep current value.")
    title = input(f"Title [{q.get('title')}]: ").strip() or q.get("title")
    lang = input(f"Language [{q.get('language')}]: ").strip() or q.get("language")
    diff = input(f"Difficulty [{q.get('difficulty')}]: ").strip() or q.get("difficulty")
    try:
        time_limit = int(input(f"Time limit [{q.get('time_limit', 0)}]: ").strip() or q.get("time_limit", 0))
    except Exception:
        time_limit = q.get("time_limit", 0)

    db.quizzes.update_one(
        {"_id": qid},
        {"$set": {"title": title, "language": lang, "difficulty": diff, "time_limit": time_limit}},
    )
    print("Updated quiz info.")


def delete_quiz(db):
    list_quizzes(db)
    qid = input("Quiz ID to delete: ").strip()
    result = db.quizzes.delete_one({"_id": qid})
    if result.deleted_count:
        print("Quiz deleted.")
    else:
        print("Quiz not found.")


# ================= ATTEMPTS =================
def view_attempts_stats(db):
    pipeline = [
        {"$group": {"_id": "$quiz_id", "avg_score": {"$avg": "$score"}, "count": {"$sum": 1}}},
        {"$sort": {"avg_score": -1}},
    ]
    res = list(db.attempts.aggregate(pipeline))
    if not res:
        print("No attempts yet.")
        return
    for r in res:
        print(str(r.get("_id")), "avg:", round(r.get("avg_score", 0), 2), "count:", r.get("count"))


# ================= RESOURCES =================
def manage_resources(db):
    while True:
        print("\n-- Resources --")
        print("1. Add resource")
        print("2. List resources")
        print("3. Delete resource")
        print("0. Back")
        c = input("Choose: ").strip()
        if c == "1":
            lang = input("Language: ").strip()
            title = input("Title: ").strip()
            url = input("URL or path: ").strip()
            notes = input("Notes (optional): ").strip()
            db.resources.insert_one({
                "language": lang,
                "title": title,
                "url": url,
                "notes": notes,
                "created_at": datetime.utcnow(),
            })
            print("Added.")
        elif c == "2":
            res = list(db.resources.find({}))
            if not res:
                print("No resources found.")
                continue
            for r in res:
                print(r.get("_id"), r.get("language"), r.get("title"), r.get("url"))
        elif c == "3":
            rid = input("resource _id to delete: ").strip()
            try:
                db.resources.delete_one({"_id": ObjectId(rid)})
            except:
                db.resources.delete_one({"_id": rid})
            print("Deleted if existed.")
        elif c == "0":
            break
        else:
            print("Invalid choice.")


# ================= CONFIG =================
def manage_config(db):
    cfg = db.config.find_one({}) or {}
    print("Current config:", cfg)
    try:
        retake = int(input("retake_limit (int): ").strip() or cfg.get("retake_limit", 3))
    except Exception:
        retake = cfg.get("retake_limit", 3)
    try:
        ratio = float(input("min_submission_ratio_for_flag (0-1): ").strip() or cfg.get("min_submission_ratio_for_flag", 0.2))
    except Exception:
        ratio = cfg.get("min_submission_ratio_for_flag", 0.2)
    db.config.update_one(
        {},
        {"$set": {"retake_limit": retake, "min_submission_ratio_for_flag": ratio}},
        upsert=True,
    )
    print("Saved.")


# ================= FEEDBACK =================
def view_feedback(db):
    feedbacks = list(db.feedback.find({}))
    if not feedbacks:
        print("No feedback yet.")
        return
    rows = [
        [
            str(f.get("_id")),
            str(f.get("user_id")),
            str(f.get("quiz_id")),
            f.get("text"),
            f.get("created_at").strftime("%Y-%m-%d %H:%M:%S") if f.get("created_at") else ""
        ]
        for f in feedbacks
    ]
    print(tabulate(rows, headers=["_id", "user_id", "quiz_id", "text", "created_at"]))


# ================= MALPRACTICE DETECTION =================
def detect_malpractice(db):
    print("\n=== Malpractice Detection ===")

    flags = []

    # 1. Too many retakes by the same user
    retake_limit = db.config.find_one({}).get("retake_limit", 3)
    pipeline_retake = [
        {"$group": {"_id": {"user": "$user_id", "quiz": "$quiz_id"}, "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": retake_limit}}}
    ]
    retake_cases = list(db.attempts.aggregate(pipeline_retake))
    for r in retake_cases:
        flags.append({
            "user_id": r["_id"]["user"],
            "quiz_id": r["_id"]["quiz"],
            "reason": f"Too many retakes ({r['count']} > {retake_limit})"
        })

    # 2. Unusually fast completion times
    pipeline_time = [
        {"$group": {"_id": "$quiz_id", "avg_time": {"$avg": "$time_taken"}}}
    ]
    quiz_times = {q["_id"]: q["avg_time"] for q in db.attempts.aggregate(pipeline_time)}
    fast_cases = db.attempts.find({})
    for a in fast_cases:
        avg_time = quiz_times.get(a["quiz_id"], None)
        if avg_time and a.get("time_taken", 99999) < 0.2 * avg_time:
            flags.append({
                "user_id": a["user_id"],
                "quiz_id": a["quiz_id"],
                "reason": f"Unusually fast completion ({a['time_taken']}s vs avg {avg_time:.1f}s)"
            })

    # 3. Same answers across users (copying detection)
    pipeline_answers = [
        {"$group": {"_id": {"quiz": "$quiz_id", "answers": "$answers"}, "users": {"$addToSet": "$user_id"}, "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": 3}}}  # suspicious if 3+ users submitted identical answers
    ]
    copy_cases = list(db.attempts.aggregate(pipeline_answers))
    for c in copy_cases:
        flags.append({
            "user_id": ", ".join(c["users"]),
            "quiz_id": c["_id"]["quiz"],
            "reason": f"Identical answer pattern across {c['count']} users"
        })

    # Store in malpractice_flags collection
    if flags:
        db.malpractice_flags.insert_many(flags)
        print("Malpractice flags stored in DB.")
        for f in flags:
            print(f)
    else:
        print("No malpractice detected.")