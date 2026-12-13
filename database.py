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


def Informations(user, role, qwen, type):
    if role not in ("user", "assistant"):
        raise ValueError("Role está errado")
    
    cur.execute("INSERT INTO qwen_memory (User_message, role, Qwen_answer, type) VALUES (?, ?, ?, ?)", (user, role, qwen, type))
    con.commit()

def verify_db(type, context):
    # FIX: without % wildcards, LIKE only matches the exact text, so it almost never found anything.
    # FIX: also search User_message, not just Qwen_answer, so the keyword can match either side of the conversation.
    cur.execute(
        "SELECT type, User_message, Qwen_answer FROM qwen_memory "
        "WHERE type LIKE ? AND (User_message LIKE ? OR Qwen_answer LIKE ?)",
        (f"%{type}%", f"%{context}%", f"%{context}%"),
    )
    resultados = cur.fetchall()

    return resultados