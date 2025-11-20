# WhatsApp Product Review Bot

This project collects product reviews from WhatsApp messages using:

- FastAPI
- Ngrok
- Twilio WhatsApp Sandbox

## How to Run

### 1. Start backend
uvicorn main:app --reload --port 8000
### 2. Start ngrok
ngrok http 8000
### 3. Paste ngrok URL into Twilio sandbox
Example:
https://xxxxx.ngrok-free.dev/whatsapp
### 4. Send a WhatsApp message to:
+1 415 523 8886
### 5. Review is captured and processed.
You can add more later.
