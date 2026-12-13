import sqlite3

con = sqlite3.connect("qwenMemory.db")
cur = con.cursor()

# CREATING TABLE
cur.execute("""CREATE TABLE IF NOT EXISTS qwen_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                User_message TEXT NOT NULL,
                role TEXT NOT NULL,
                Qwen_answer TEXT NOT NULL,
                type TEXT NOT NULL
                )
            """);


def Informations(user, role, qwen):
    if role not in ("user", "assistant"):
        raise ValueError("Role está errado")
    
    cur.execute("INSERT INTO qwen_memory (User_message, role, Qwen_answer) VALUES (?, ?, ?)", (user, role, qwen))
    con.commit()