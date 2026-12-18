from database import init_db, get_db
from flask import Flask, render_template, request, redirect, url_for, abort, session

app = Flask(__name__, template_folder="templates")
app.secret_key = "super_secret_hw8_key"

@app.get("/signup")
def signup_page():
    return render_template("signup.html")

@app.post("/signup")
def signup_form():
    username: str = request.form.get("username", "").strip()
    password: str = request.form.get("password", "").strip()

    if not username or not password:
        return render_template("signup.html", error="Username and password are required.")

    with get_db() as db:
        cursor = db.cursor()
        existing = cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        if existing:
            return render_template("signup.html", error="Username already exists.")

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        db.commit()

    return redirect(url_for("login_page"))

@app.get("/login")
def login_page():
    return render_template("login.html")

@app.post("/login")
def login_form():
    username: str = request.form.get("username", "").strip()
    password: str = request.form.get("password", "").strip()

    with get_db() as db:
        cursor = db.cursor()
        user = cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password)
        ).fetchone()

    if not user:
        return render_template("login.html", error="Invalid username or password.")

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return redirect(url_for("main"))

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("main"))

@app.get("/product/<int:pid>/edit")
def edit_product_page(pid: int):
    with get_db() as db:
        cursor = db.cursor()
        product = cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (pid,)
        ).fetchone()
        if not product:
            abort(404)
        return render_template("product_edit.html", product=product)

@app.post("/product/<int:pid>/edit")
def edit_product(pid: int):
    with get_db() as db:
        cursor = db.cursor()
        product = cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (pid,)
        ).fetchone()
        if not product:
            return redirect("/products")

        name: str = request.form.get("name", "").strip()
        price: int = request.form.get("price", 0, type=int)
        details: str = request.form.get("details", "").strip()

        cursor.execute(
            "UPDATE products SET name = ?, price = ?, details = ? WHERE id = ?",
            (name, price, details, pid)
        )
        db.commit()

    return redirect("/products")

@app.get("/product/<int:pid>")
def product_details_page(pid: int):
    with get_db() as db:
        cursor = db.cursor()
        product = cursor.execute(
            """
            SELECT products.*, users.username AS author
            FROM products
            LEFT JOIN users ON products.user_id = users.id
            WHERE products.id = ?
            """,
            (pid,)
        ).fetchone()
        if not product:
            abort(404)
        return render_template("product.html", product=product)

@app.get("/product/<int:pid>/delete")
def delete_product_page(pid: int):
    with get_db() as db:
        cursor = db.cursor()
        product = cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (pid,)
        ).fetchone()
        if not product:
            abort(404)
        return render_template("delete.html", product=product)

@app.post("/product/<int:pid>/delete")
def delete_product_form(pid: int):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (pid,))
        db.commit()
    return redirect("/products")

@app.get("/products")
def products():
    with get_db() as db:
        cursor = db.cursor()
        products = cursor.execute(
            """
            SELECT products.*, users.username AS author
            FROM products
            LEFT JOIN users ON products.user_id = users.id
            """
        ).fetchall()
        return render_template("products.html", products=products)

@app.get("/add")
def add_product_page():
    return render_template("add.html")

@app.post("/add")
def add_product_form():
    name: str = request.form.get("name", "").strip()
    price: int = request.form.get("price", 0, type=int)
    details: str = request.form.get("details", "").strip()
    user_id = session.get("user_id")

    if price <= 0 or not name:
        return redirect("/products")

    with get_db() as db:
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, details, user_id) VALUES (?, ?, ?, ?)",
            (name, price, details, user_id)
        )
        db.commit()

    return redirect("/products")

@app.route("/")
def main():
    return render_template("main.html")

if __name__ == "__main__":
    init_db(app)
    app.run(host="0.0.0.0", port=9000, debug=True)
