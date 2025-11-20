# main.py
import os
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("Set DATABASE_URL in .env")

# Connect to Postgres
conn = psycopg2.connect(DATABASE_URL)
conn.autocommit = True
cur = conn.cursor(cursor_factory=RealDictCursor)

app = FastAPI(title="WhatsApp Product Review Collector")

conversations = {}

def save_review(contact_number: str, user_name: str, product_name: str, product_review: str):
    sql = """
    INSERT INTO reviews (contact_number, user_name, product_name, product_review)
    VALUES (%s, %s, %s, %s)
    RETURNING id, created_at;
    """
    cur.execute(sql, (contact_number, user_name, product_name, product_review))
    return cur.fetchone()

@app.post("/whatsapp", response_class=PlainTextResponse)
async def whatsapp_webhook(From: str = Form(...), Body: str = Form(...)):
    contact = From.strip()            # e.g. "whatsapp:+919XXXXXXXXX"
    message = Body.strip()
    state = conversations.get(contact, {"stage": 1})

    if state["stage"] == 1:
        conversations[contact] = {"stage": 2}
        return "Which product is this review for?"

    if state["stage"] == 2:
        product = message
        conversations[contact].update({"product": product, "stage": 3})
        return "What's your name?"

    if state["stage"] == 3:
        name = message
        conversations[contact].update({"name": name, "stage": 4})
        product = conversations[contact]["product"]
        return f"Please send your review for {product}."

    if state["stage"] == 4:
        review = message
        product = conversations[contact].get("product", "")
        name = conversations[contact].get("name", "")
        try:
            save_review(contact, name, product, review)
        except Exception as e:
            print("DB error:", e)
            raise HTTPException(status_code=500, detail="DB save failed")
        conversations.pop(contact, None)
        return f"Thanks {name} -- your review for {product} has been recorded."

    conversations.pop(contact, None)
    conversations[contact] = {"stage": 2}
    return "Which product is this review for?"

@app.get("/api/reviews")
def get_reviews():
    cur.execute("SELECT id, contact_number, user_name, product_name, product_review, created_at FROM reviews ORDER BY created_at DESC")
    rows = cur.fetchall()
    return [dict(r) for r in rows]

@app.get("/")
def root():
    return {"status": "ok"}
