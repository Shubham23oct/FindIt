import os

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

# Session security
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "findit-development-secret-change-before-deployment"
)


# =====================================
# DATABASE CONNECTION
# =====================================



def get_db_connection():
    password = os.environ.get("MYSQL_PASSWORD")

    if not password:
        raise RuntimeError("MYSQL_PASSWORD is not set.")

    return mysql.connector.connect(
        host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
        port=int(os.environ.get("MYSQL_PORT", "3306")),
        user=os.environ.get("MYSQL_USER", "root"),
        password=password,
        database=os.environ.get("MYSQL_DATABASE", "findit_db"),
        connection_timeout=5
    )


# =====================================
# HOMEPAGE
# =====================================

@app.route("/")
def home():
    print("HOMEPAGE ROUTE CALLED")
    return render_template("index.html")


# =====================================
# USER REGISTRATION
# =====================================

@app.route("/register", methods=["GET", "POST"])
def register():

    error = None

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email:
            error = "Please enter your name and email."

        elif password != confirm_password:
            error = "Passwords do not match."

        elif len(password) < 8:
            error = "Password must contain at least 8 characters."

        else:
            connection = None
            cursor = None

            try:
                connection = get_db_connection()
                cursor = connection.cursor()

                cursor.execute(
                    "SELECT id FROM users WHERE email = %s",
                    (email,)
                )

                existing_user = cursor.fetchone()

                if existing_user:
                    error = "This email is already registered."

                else:
                    hashed_password = generate_password_hash(password)

                    cursor.execute(
                        """
                        INSERT INTO users
                        (full_name, email, password)
                        VALUES (%s, %s, %s)
                        """,
                        (full_name, email, hashed_password)
                    )

                    connection.commit()

                    return redirect(url_for("login"))

            except (mysql.connector.Error, RuntimeError) as exc:
                app.logger.error("Registration failed: %s", exc)
                error = "Unable to register. Please try again."

            finally:
                if cursor:
                    cursor.close()

                if connection and connection.is_connected():
                    connection.close()

    return render_template("register.html", error=error)


# =====================================
# USER LOGIN
# =====================================

@app.route("/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

            if user and check_password_hash(
                user["password"], password
            ):

                session.clear()

                session["user_id"] = user["id"]
                session["user_name"] = user["full_name"]

                return redirect(url_for("home"))

            else:
                error = "Invalid email or password."

        except (mysql.connector.Error, RuntimeError) as exc:
            app.logger.error("Login failed: %s", exc)
            error = "Unable to login. Please try again."

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("login.html", error=error)


# =====================================
# USER LOGOUT
# =====================================

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("home"))


# =====================================
# REPORT LOST / FOUND ITEMS
# =====================================

@app.route("/report/<item_type>", methods=["GET", "POST"])
def report(item_type):

    if item_type not in ["lost", "found"]:
        return "Invalid report type", 404

    success = None

    if request.method == "POST":

        item_name = request.form.get("item_name")
        category = request.form.get("category")
        description = request.form.get("description")
        location = request.form.get("location")
        item_date = request.form.get("item_date")

        contact_name = request.form.get("contact_name")
        phone = request.form.get("phone")
        email = request.form.get("email")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            query = """
                INSERT INTO items (
                    item_name,
                    category,
                    description,
                    location,
                    item_date,
                    item_type,
                    contact_name,
                    phone,
                    email
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                item_name,
                category,
                description,
                location,
                item_date,
                item_type,
                contact_name,
                phone,
                email
            )

            cursor.execute(query, values)
            connection.commit()

            success = "Your report was submitted successfully!"

        except (mysql.connector.Error, RuntimeError) as exc:
            app.logger.error("Report submission failed: %s", exc)
            success = "Unable to submit your report. Please try again."

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template(
        "report.html",
        item_type=item_type,
        success=success
    )


# =====================================
# VIEW AND SEARCH ITEMS
# =====================================

@app.route("/items")
def view_items():

    search = request.args.get("search", "").strip()

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if search:

            search_value = f"%{search}%"

            query = """
                SELECT * FROM items
                WHERE item_type = %s
                AND (
                    item_name LIKE %s
                    OR category LIKE %s
                    OR description LIKE %s
                    OR location LIKE %s
                )
                ORDER BY created_at DESC
            """

            # Lost items
            values = (
                "lost",
                search_value,
                search_value,
                search_value,
                search_value
            )

            cursor.execute(query, values)
            lost_items = cursor.fetchall()

            # Found items
            values = (
                "found",
                search_value,
                search_value,
                search_value,
                search_value
            )

            cursor.execute(query, values)
            found_items = cursor.fetchall()

        else:

            cursor.execute("""
                SELECT * FROM items
                WHERE item_type = 'lost'
                ORDER BY created_at DESC
            """)

            lost_items = cursor.fetchall()

            cursor.execute("""
                SELECT * FROM items
                WHERE item_type = 'found'
                ORDER BY created_at DESC
            """)

            found_items = cursor.fetchall()

    except (mysql.connector.Error, RuntimeError) as exc:
        app.logger.error("Loading items failed: %s", exc)
        return "Unable to load items. Please check your database connection.", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return render_template(
        "items.html",
        lost_items=lost_items,
        found_items=found_items,
        search=search
    )


# =====================================
# DELETE ITEM
# =====================================

@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM items WHERE id = %s",
            (item_id,)
        )

        connection.commit()

    except (mysql.connector.Error, RuntimeError) as exc:
        app.logger.error("Deleting item %s failed: %s", item_id, exc)
        return "Unable to delete item.", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for("view_items"))


# =====================================
# EDIT ITEM
# =====================================

@app.route("/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item(item_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            item_name = request.form.get("item_name")
            category = request.form.get("category")
            description = request.form.get("description")
            location = request.form.get("location")
            item_date = request.form.get("item_date")

            contact_name = request.form.get("contact_name")
            phone = request.form.get("phone")
            email = request.form.get("email")

            query = """
                UPDATE items
                SET
                    item_name = %s,
                    category = %s,
                    description = %s,
                    location = %s,
                    item_date = %s,
                    contact_name = %s,
                    phone = %s,
                    email = %s
                WHERE id = %s
            """

            values = (
                item_name,
                category,
                description,
                location,
                item_date,
                contact_name,
                phone,
                email,
                item_id
            )

            cursor.execute(query, values)
            connection.commit()

            return redirect(url_for("view_items"))

        cursor.execute(
            "SELECT * FROM items WHERE id = %s",
            (item_id,)
        )

        item = cursor.fetchone()

        if not item:
            return "Item not found", 404

        return render_template("edit.html", item=item)

    except (mysql.connector.Error, RuntimeError) as exc:
        app.logger.error("Editing item %s failed: %s", item_id, exc)
        return "Unable to edit item. Please try again.", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# =====================================
# RUN FLASK APPLICATION
# =====================================

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)