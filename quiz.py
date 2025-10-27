# quiz.py - complete with admin login, user login, and quiz management
from datetime import datetime
from tabulate import tabulate
import admin as admin_mod
import user as user_mod


# ================== QUIZ ID GENERATOR ==================
def get_next_quiz_id(db):
    counter = db.counters.find_one_and_update(
        {"_id": "quizid"},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )
    return str(counter["seq"]).zfill(5)  # 00001, 00002, etc.


# ================== QUIZ ENTRY ==================
def quiz_entry(db):
    """Unified entry point for Quiz Module"""
    while True:
        print("\n=== QUIZ MODULE ===")
        print("1. Admin Login")
        print("2. User Login")
        print("0. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            if admin_mod.admin_login():  # call admin.py login
                quiz_admin_menu(db)
        elif choice == "2":
            u = user_mod.user_login(db)  # call user.py login
            if u:
                user_mod.user_menu(db, u)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


# ================== ADMIN MENU ==================
def quiz_admin_menu(db):
    while True:
        print("\n-- QUIZ ADMIN MENU --")
        print("1. List quizzes")
        print("2. Create quiz")
        print("3. Delete quiz")
        print("0. Back")
        c = input("Choice: ").strip()
        if c == "1":
            list_quizzes(db)
        elif c == "2":
            create_quiz(db)
        elif c == "3":
            delete_quiz(db)
        elif c == "0":
            break
        else:
            print("Invalid choice.")


# ================== TAKE QUIZ ==================
def take_quiz_for_user(db, user, quiz_id=None, retake=False):
    if not quiz_id:
        quizzes = list(db.quizzes.find({}, {"_id": 1, "title": 1}))
        if not quizzes:
            print("No quizzes available.")
            return

        print("\nAvailable quizzes:")
        print(tabulate([[q["_id"], q["title"]] for q in quizzes],
                       headers=["Quiz ID", "Title"]))

        quiz_id = input("Enter quiz ID to take: ").strip()

    quiz = db.quizzes.find_one({"_id": quiz_id})
    if not quiz:
        print("Quiz not found.")
        return

    if retake:
        last_attempt = db.attempts.find_one(
            {"user_id": user["_id"], "quiz_id": quiz_id},
            sort=[("created_at", -1)]
        )
        if not last_attempt:
            print("You have not attempted this quiz before.")
            return

    print(f"\n=== Starting Quiz: {quiz['title']} ===")

    score = 0
    questions = quiz.get("questions", [])

    for q in questions:
        question_text = q.get("q") or q.get("question") or q.get("text")
        options = q.get("choices") or q.get("options") or []
        correct_answer = q.get("answer")

        if not question_text:
            print("⚠️ Skipping invalid question:", q)
            continue

        print("\nQ:", question_text)
        for i, opt in enumerate(options, 1):
            print(f"{i}. {opt}")

        ans = input("Your answer (1-4 or text): ").strip()
        is_correct = False

        if ans.isdigit() and 1 <= int(ans) <= len(options):
            idx = int(ans) - 1
            if isinstance(correct_answer, int) and idx == correct_answer:
                is_correct = True
            elif isinstance(correct_answer, str) and options[idx] == correct_answer:
                is_correct = True
        else:
            if ans == correct_answer:
                is_correct = True

        if is_correct:
            print("✅ Correct!")
            score += 1
        else:
            print("❌ Wrong!")

    print(f"\nQuiz completed. Score: {score}/{len(questions)}")

    attempt = {
        "user_id": user["_id"],
        "quiz_id": quiz_id,
        "score": score,
        "total": len(questions),
        "created_at": datetime.utcnow(),
    }
    db.attempts.insert_one(attempt)
    print("Attempt recorded.")


# ================== CREATE QUIZ (Admin) ==================
def create_quiz(db):
    title = input("Quiz Title: ").strip()
    quiz_id = get_next_quiz_id(db)

    questions = []
    while True:
        qtext = input("Question (leave blank to finish): ").strip()
        if not qtext:
            break
        opts = []
        for i in range(4):
            opts.append(input(f"Option {i+1}: ").strip())
        ans = int(input("Correct option number (1-4): ")) - 1

        questions.append({
            "q": qtext,
            "choices": opts,
            "answer": ans
        })

    quiz = {
        "_id": quiz_id,
        "title": title,
        "questions": questions,
        "created_at": datetime.utcnow(),
    }
    db.quizzes.insert_one(quiz)
    print(f"Quiz '{title}' created with ID {quiz_id}")


# ================== LIST QUIZZES (Admin) ==================
def list_quizzes(db):
    quizzes = list(db.quizzes.find({}, {"_id": 1, "title": 1}))
    if not quizzes:
        print("No quizzes found.")
        return
    print(tabulate([[q["_id"], q["title"]] for q in quizzes],
                   headers=["Quiz ID", "Title"]))


# ================== DELETE QUIZ (Admin) ==================
def delete_quiz(db):
    quiz_id = input("Enter Quiz ID to delete: ").strip()
    res = db.quizzes.delete_one({"_id": quiz_id})
    if res.deleted_count:
        print("Quiz deleted.")
    else:
        print("Quiz not found.")


