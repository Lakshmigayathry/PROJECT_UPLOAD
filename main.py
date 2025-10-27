# main.py - corrected entrypoint
from db import get_db
import admin, user, quiz

def main():
    db = get_db()
    while True:
        print("\n=== Programming Quiz Platform ===")
        print("1. Admin")
        print("2. User")
        print("3. Quiz Module")
        print("0. Exit")
        c = input("Choose: ").strip()
        if c == "1":
            if admin.admin_login():
                admin.admin_menu(db)
        elif c == "2":
            print("1. Register\n2. Login\n0. Back")
            ch = input("Choice: ").strip()
            if ch == "1":
                user.register(db)
            elif ch == "2":
                u = user.user_login(db)
                if u:
                    user.user_menu(db, u)
            elif ch == "0":
                pass
            else:
                print("Invalid.")
        elif c == "3":
            quiz.quiz_entry(db)
        elif c == "0":
            print("Bye.")
            break
        else:
            print("Invalid.")

if __name__ == '__main__':
    main()

def get_next_quiz_id(db):
    """
    Generate the next quiz ID in the format Q0001, Q0002, etc.
    """
    last_quiz = db.quizzes.find_one(
        {"_id": {"$regex": "^Q"}}, sort=[("_id", -1)]
    )
    if last_quiz and "_id" in last_quiz:
        last_id = last_quiz["_id"]
        try:
            num = int(last_id[1:]) + 1
        except ValueError:
            num = 1
    else:
        num = 1
    return f"Q{num:04d}"

