from flask import Flask, jsonify, request

app = Flask(__name__)

users = [
    {"id": 1, "name": "Elshen Agazade", "email": "elshen@example.com", "age": 20, "role": "student"},
    {"id": 2, "name": "Bahar Qedimova", "email": "bahar@example.com", "age": 19, "role": "admin"},
]
next_id = 3


def find_user(user_id):
    return next((u for u in users if u["id"] == user_id), None)


def email_exists(email, exclude_id=None):
    return any(u["email"].lower() == email.lower() and u["id"] != exclude_id for u in users)


@app.route("/users", methods=["GET"])
def get_users():
    return jsonify(users), 200


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = find_user(user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user), 200


@app.route("/users", methods=["POST"])
def create_user():
    global next_id
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400
    if email_exists(email):
        return jsonify({"error": "Email already exists"}), 400

    user = {
        "id": next_id,
        "name": name,
        "email": email,
        "age": data.get("age"),
        "role": (data.get("role") or "student").strip(),
    }
    next_id += 1
    users.append(user)
    return jsonify(user), 201


@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    user = find_user(user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400
    if email_exists(email, exclude_id=user_id):
        return jsonify({"error": "Email already exists"}), 400

    user["name"] = name
    user["email"] = email
    if "age" in data:
        user["age"] = data["age"]
    if "role" in data and data["role"]:
        user["role"] = data["role"].strip()
    return jsonify(user), 200


@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = find_user(user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    users.remove(user)
    return jsonify({"message": f"User {user_id} deleted"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)