from agent import chat
from config import DEFAULT_USER_ID

while True:
    query = input("User >> ")
    if query in ("exit", "quit"):
        print("Twas nice chatting with you!")
        break
    else:
        print(chat(query = query, user_id = DEFAULT_USER_ID))




