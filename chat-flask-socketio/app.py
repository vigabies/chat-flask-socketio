import os
import time

from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-troque-em-producao")
socketio = SocketIO(app)

MAX_MESSAGE_LENGTH = 500
MAX_USERNAME_LENGTH = 20

# sid (id da conexão) -> nome do usuário
users = {}


def build_message(user, text, system=False):
    return {
        "user": user,
        "text": text,
        "system": system,
        "timestamp": int(time.time() * 1000),  # o navegador formata no fuso do usuário
    }


@app.route("/")
def index():
    return render_template("index.html")


@socketio.on("join")
def handle_join(username):
    username = str(username).strip()[:MAX_USERNAME_LENGTH]
    if not username:
        return

    users[request.sid] = username
    emit("message", build_message("Sistema", f"{username} entrou no chat", system=True), broadcast=True)
    emit("online", len(users), broadcast=True)


@socketio.on("message")
def handle_message(text):
    username = users.get(request.sid)
    if not username:  # só quem entrou no chat pode enviar
        return

    text = str(text).strip()[:MAX_MESSAGE_LENGTH]
    if not text:
        return

    emit("message", build_message(username, text), broadcast=True)


@socketio.on("disconnect")
def handle_disconnect():
    username = users.pop(request.sid, None)
    if username:
        emit("message", build_message("Sistema", f"{username} saiu do chat", system=True), broadcast=True)
        emit("online", len(users), broadcast=True)


if __name__ == "__main__":
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)
