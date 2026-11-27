
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, current_user
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "profile-management-secret"

app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

login_manager = LoginManager()
login_manager.init_app(app)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

class User(UserMixin):
    def __init__(self, user_id):
        self.id = user_id

@login_manager.user_loader
def load_user(user_id):
    return User(int(user_id))

def get_db():
    return sqlite3.connect("profile_management.db")

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

@app.route("/")
def home():
    return redirect(url_for("profile"))

@app.route("/login")
def login():
    login_user(User(1))
    return redirect(url_for("profile"))

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        new_name = request.form.get("display_name", "").strip()
        image = request.files.get("profile_picture")

        if new_name:
            cursor.execute(
                "UPDATE user_profiles SET display_name = ? WHERE user_id = ?",
                (new_name, current_user.id)
            )

        if image and image.filename:
            if not allowed_file(image.filename):
                flash("Only JPG, JPEG, and PNG files are allowed!")
            elif image.mimetype not in ["image/jpeg", "image/png"]:
                flash("Invalid image MIME type!")
            else:
                filename = secure_filename(image.filename)
                image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

                cursor.execute(
                    "UPDATE user_profiles SET image_filename = ? WHERE user_id = ?",
                    (filename, current_user.id)
                )
                flash("Profile picture uploaded successfully!")

        conn.commit()

    cursor.execute(
        "SELECT display_name, image_filename FROM user_profiles WHERE user_id = ?",
        (current_user.id,)
    )
    user = cursor.fetchone()
    conn.close()

    return render_template("dashboard.html", user=user)

if __name__ == "__main__":
    app.run(port=5000, debug=False, use_reloader=False)
