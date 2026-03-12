from flask import Flask, render_template, request, jsonify, session, redirect
import x
import uuid
import time
from flask_session import Session
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash

from icecream import ic
ic.configureOutput(prefix=f'___________ |', includeContext=True)

app = Flask(__name__)

app.config['SESSION_TYPE'] = 'filesystem'
Session(app)


def tip_response(status, message, code):
    ___tip = render_template("___tip.html", status=status, message=message)
    return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", code


def validate_destination_payload():
    destination_name = x.validate_destination_name()
    destination_country = x.validate_destination_country()
    destination_city = x.validate_destination_city()
    destination_start_date = x.validate_destination_start_date()
    destination_end_date = x.validate_destination_end_date()
    destination_budget = x.validate_destination_budget()
    destination_rating = x.validate_destination_rating()
    destination_type = x.validate_destination_type()
    destination_notes = x.validate_destination_notes()

    if destination_start_date > destination_end_date:
        raise Exception("company_exception destination_date_order")

    return {
        "destination_name": destination_name,
        "destination_country": destination_country,
        "destination_city": destination_city,
        "destination_start_date": destination_start_date,
        "destination_end_date": destination_end_date,
        "destination_budget": destination_budget,
        "destination_rating": destination_rating,
        "destination_type": destination_type,
        "destination_notes": destination_notes
    }


def map_destination_error(error_text):
    errors = {
        "destination_name": f"Destination name must be {x.DESTINATION_NAME_MIN}-{x.DESTINATION_NAME_MAX} characters",
        "destination_country": f"Country must be {x.DESTINATION_COUNTRY_MIN}-{x.DESTINATION_COUNTRY_MAX} characters",
        "destination_city": f"City must be {x.DESTINATION_CITY_MIN}-{x.DESTINATION_CITY_MAX} characters",
        "destination_start_date": "Start date must use YYYY-MM-DD",
        "destination_end_date": "End date must use YYYY-MM-DD",
        "destination_budget": "Budget must be a valid positive number",
        "destination_rating": "Rating must be from 1 to 5",
        "destination_type": "Please choose a valid destination type",
        "destination_notes": f"Notes must be max {x.DESTINATION_NOTES_MAX} characters",
        "destination_date_order": "End date must be the same day or after start date",
        "destination_pk": "Invalid destination id"
    }
    for key, message in errors.items():
        if f"company_exception {key}" in error_text:
            return message
    return "System under maintenance"


################################
@app.get("/")
@x.no_cache
def show_home():
    try:
        return redirect("/destinations")
    except Exception as ex:
        ic(ex)
        return "ups"


################################
@app.get("/destinations")
@x.no_cache
def show_destinations():
    try:
        user = session.get("user", "")
        db, cursor = x.db()
        q = """
            SELECT destination_pk, user_fk, destination_name, destination_country,
                   destination_city, destination_start_date, destination_end_date,
                   destination_budget, destination_rating, destination_type,
                   destination_notes, destination_created_at
            FROM destinations
            ORDER BY destination_created_at DESC
        """
        cursor.execute(q)
        destinations = cursor.fetchall()

        return render_template(
            "page_destinations.html",
            user=user,
            x=x,
            destinations=destinations
        )
    except Exception as ex:
        ic(ex)
        return "ups"
    finally:
        if "cursor" in locals(): cursor.close()
        if "db" in locals(): db.close()


################################
@app.get("/destinations/new")
@x.no_cache
def show_create_destination():
    try:
        user = session.get("user", "")
        if not user:
            return redirect("/login")
        return render_template(
            "page_destination_new.html",
            user=user,
            x=x,
            destination={},
            destination_types=x.DESTINATION_TYPES
        )
    except Exception as ex:
        ic(ex)
        return "ups"


################################
@app.post("/api-destinations")
def api_create_destination():
    try:
        user = session.get("user", "")
        if not user:
            return tip_response("error", "You must be logged in", 401)

        payload = validate_destination_payload()

        destination_pk = uuid.uuid4().hex
        destination_created_at = int(time.time())

        db, cursor = x.db()
        q = """
            INSERT INTO destinations (
                destination_pk, user_fk, destination_name, destination_country,
                destination_city, destination_start_date, destination_end_date,
                destination_budget, destination_rating, destination_type,
                destination_notes, destination_created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(
            q,
            (
                destination_pk,
                user["user_pk"],
                payload["destination_name"],
                payload["destination_country"],
                payload["destination_city"],
                payload["destination_start_date"],
                payload["destination_end_date"],
                payload["destination_budget"],
                payload["destination_rating"],
                payload["destination_type"],
                payload["destination_notes"],
                destination_created_at
            )
        )
        db.commit()

        return """
            <browser mix-redirect="/destinations"></browser>
        """
    except Exception as ex:
        ic(ex)
        return tip_response("error", map_destination_error(str(ex)), 400)
    finally:
        if "cursor" in locals(): cursor.close()
        if "db" in locals(): db.close()


################################
@app.get("/destinations/<destination_pk>")
@x.no_cache
def show_edit_destination(destination_pk):
    try:
        user = session.get("user", "")
        if not user:
            return redirect("/login")

        destination_pk = x.validate_destination_pk(destination_pk)

        db, cursor = x.db()
        q = "SELECT * FROM destinations WHERE destination_pk = %s LIMIT 1"
        cursor.execute(q, (destination_pk, ))
        destination = cursor.fetchone()
        if not destination:
            return redirect("/destinations")

        return render_template(
            "page_destination_edit.html",
            user=user,
            x=x,
            destination=destination,
            destination_types=x.DESTINATION_TYPES
        )
    except Exception as ex:
        ic(ex)
        return tip_response("error", map_destination_error(str(ex)), 400)
    finally:
        if "cursor" in locals(): cursor.close()
        if "db" in locals(): db.close()


################################
@app.patch("/api-destinations/<destination_pk>")
def api_update_destination(destination_pk):
    try:
        user = session.get("user", "")
        if not user:
            return tip_response("error", "You must be logged in", 401)

        destination_pk = x.validate_destination_pk(destination_pk)
        payload = validate_destination_payload()

        db, cursor = x.db()
        q = """
            UPDATE destinations
            SET destination_name = %s,
                destination_country = %s,
                destination_city = %s,
                destination_start_date = %s,
                destination_end_date = %s,
                destination_budget = %s,
                destination_rating = %s,
                destination_type = %s,
                destination_notes = %s
            WHERE destination_pk = %s
            LIMIT 1
        """
        cursor.execute(
            q,
            (
                payload["destination_name"],
                payload["destination_country"],
                payload["destination_city"],
                payload["destination_start_date"],
                payload["destination_end_date"],
                payload["destination_budget"],
                payload["destination_rating"],
                payload["destination_type"],
                payload["destination_notes"],
                destination_pk
            )
        )
        db.commit()

        return """
            <browser mix-after-begin="#tooltip"><div class="tip ok" mix-remove mix-fade-3000>Destination updated</div></browser>
        """
    except Exception as ex:
        ic(ex)
        return tip_response("error", map_destination_error(str(ex)), 400)
    finally:
        if "cursor" in locals(): cursor.close()
        if "db" in locals(): db.close()


################################
@app.delete("/api-destinations/<destination_pk>")
def api_delete_destination(destination_pk):
    try:
        user = session.get("user", "")
        if not user:
            return tip_response("error", "You must be logged in", 401)

        destination_pk = x.validate_destination_pk(destination_pk)

        db, cursor = x.db()
        q = "DELETE FROM destinations WHERE destination_pk = %s LIMIT 1"
        cursor.execute(q, (destination_pk, ))
        db.commit()

        from_page = request.args.get("from", "").strip()
        if from_page == "edit":
            return """
                <browser mix-redirect="/destinations"></browser>
            """

        return f"""
            <browser mix-remove="#destination-{destination_pk}"></browser>
            <browser mix-after-begin="#tooltip"><div class="tip ok" mix-remove mix-fade-3000>Destination deleted</div></browser>
        """
    except Exception as ex:
        ic(ex)
        return tip_response("error", map_destination_error(str(ex)), 400)
    finally:
        if "cursor" in locals(): cursor.close()
        if "db" in locals(): db.close()

################################
@app.get("/signup")
@x.no_cache
def show_signup():
    try:
        user = session.get("user", "")
        return render_template("page_signup.html", user=user, x=x)
    except Exception as ex:
        ic(ex)
        return "ups"
    
################################
@app.post("/api-create-user")
def api_create_user():
    try:
        user_first_name = x.validate_user_first_name()
        user_last_name = x.validate_user_last_name()
        user_email = x.validate_user_email()
        user_password = x.validate_user_password()
        user_hashed_password = generate_password_hash(user_password)
        #ic(user_hashed_password) # 'scrypt:32768:8:1$SB8NGVA1jFrAW1sm$b2e6cfae5bd52879eeb3bca61fdc31251f608e1c202590ff9a3e12b617d3f78f3f23055adc95d423feed3a87e9f8cda9db0012ed9779f155cad15b1bf06e4b2f'

        user_pk = uuid.uuid4().hex
        user_created_at = int(time.time())

        db, cursor = x.db()
        q = "INSERT INTO users VALUES(%s, %s, %s, %s, %s, %s)"
        cursor.execute(q, (user_pk, user_first_name, user_last_name, user_email, user_hashed_password, user_created_at))
        db.commit()

        form_signup = render_template("___form_signup.html", x=x)

        return f"""
        <browser mix-replace="form">{form_signup}</browser>
        <browser mix-redirect="/login"></browser>
        """

    except Exception as ex:
        ic(ex)
        if "company_exception user_first_name" in str(ex):
            error_message = f"user first name {x.USER_FIRST_NAME_MIN} to {x.USER_FIRST_NAME_MAX} characters"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        if "company_exception user_last_name" in str(ex):
            error_message = f"user last name {x.USER_LAST_NAME_MIN} to {x.USER_LAST_NAME_MAX} characters"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        if "company_exception user_email" in str(ex):
            error_message = f"user email invalid"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        if "company_exception user_password" in str(ex):
            error_message = f"user password {x.USER_PASSWORD_MIN} to {x.USER_PASSWORD_MAX} characters"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        if "Duplicate entry" in str(ex) and "user_email" in str(ex):
            error_message = "Email already exists"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        #Worst case
        error_message = "System under maintenance" 
        ___tip = render_template("___tip.html", status="error", message=error_message)
        return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 500
    
    finally:
        if "cursor" in locals(): cursor.close()
        if "db" in locals(): db.close()


################################
@app.get("/login")
@x.no_cache
def show_login():
    try:
        user = session.get("user", "")
        if not user:
            return render_template("page_login.html", user=user, x=x)
        return redirect("/profile")
    except Exception as ex:
        ic(ex)
        return "ups"

################################
@app.post("/api-login")
def api_login():
    try:
        user_email = x.validate_user_email()
        user_password = x.validate_user_password()

        db, cursor = x.db()
        q = "SELECT * FROM users WHERE user_email = %s"
        cursor.execute(q, (user_email, ))
        user = cursor.fetchone()
        if not user: 
            error_message = "Email not registered"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        if not check_password_hash(user["user_password"], user_password):
            error_message = "Invalid credentials"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        user.pop("user_password")
        session["user"] = user
        ic(user)

        db.commit()

        return f""" <browser mix-redirect="/destinations"></browser>"""

    except Exception as ex:
        ic(ex)
        
        if "company_exception user_email" in str(ex):
            error_message = f"user email invalid"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        if "company_exception user_password" in str(ex):
            error_message = f"user password {x.USER_PASSWORD_MIN} to {x.USER_PASSWORD_MAX} characters"
            ___tip = render_template("___tip.html", status="error", message=error_message)
            return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 400
        
        #Worst case
        error_message = "System under maintenance" 
        ___tip = render_template("___tip.html", status="error", message=error_message)
        return f"""<browser mix-after-begin="#tooltip">{___tip}</browser>""", 500
    
    finally:
        if "cursor" in locals(): cursor.close()
        if "db" in locals(): db.close()

    
################################
@app.get("/profile")
@x.no_cache
def show_profile():
    try:
        user = session.get("user", "")
        if not user:
            return redirect("/login")
        return render_template("page_profile.html", user=user, x=x)
    except Exception as ex:
        ic(ex)
        return "ups"
    
################################
@app.get("/logout")
def logout():
    try:
        session.clear()
        return redirect("/login")
    except Exception as ex:
        ic(ex)
        return "ups"