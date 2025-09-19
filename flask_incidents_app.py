from flask import Flask, jsonify, request
import uuid
from datetime import datetime

app = Flask(__name__)

# Хранилище данных
datastore = {
    "users": {},
    "roles": {},
    "incidents": [],
}

class Role:
    def __init__(self, title, level):
        self.title = title
        self.level = level
    def to_dict(self):
        return {"title": self.title, "level": self.level}

class User:
    def __init__(self, uid, first_name, last_name, email, password, role=None):
        self.uid = uid
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.password = password
        self.role = role or Role("No Role", 0)
    def check_permission(self, required_level):
        return self.role.level >= required_level
    def to_dict(self):
        return {
            "uid": self.uid,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "password": self.password,
            "role": self.role.to_dict()
        }

@app.route("/api/incidents", methods=["GET"])
def list_incidents():
    incidents = datastore["incidents"]
    return jsonify({"incidents": incidents})

@app.route("/api/create_incident", methods=["POST"])
def create_incident():
    data = request.json
    incident_type = data.get("type")
    description = data.get("description")
    timestamp = datetime.now().isoformat()
    incident_id = str(uuid.uuid4())
    incident_data = {
        "id": incident_id,
        "type": incident_type,
        "description": description,
        "timestamp": timestamp,
        "status": "Создан"
    }
    datastore["incidents"].append(incident_data)
    return jsonify({"message": f'Инцидент "{incident_type}" успешно создан.', "incident": incident_data}), 201

@app.route("/api/register_user", methods=["POST"])
def register_user():
    data = request.json
    first_name = data.get("firstName")
    last_name = data.get("lastName")
    email = data.get("email")
    password = data.get("password")
    role_title = data.get("roleTitle", "No Role")
    user_id = str(uuid.uuid4())
    user_role = datastore["roles"].get(role_title, Role(role_title, 0))
    new_user = User(uid=user_id, first_name=first_name, last_name=last_name, email=email, password=password, role=user_role)
    datastore["users"][new_user.uid] = new_user.to_dict()
    return jsonify({"message": f"Пользователь '{first_name}' успешно зарегистрирован.", "user": new_user.to_dict()}), 201

if __name__ == "__main__":
    app.run(debug=True)
