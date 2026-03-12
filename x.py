from flask import request, make_response
import mysql.connector
import re # Regular expressions also called Regex
from functools import wraps

##############################
def db():
    try:
        db = mysql.connector.connect(
            host = "mariadb",
            user = "root",  
            password = "password",
            database = "2026_1_travel"
        )
        cursor = db.cursor(dictionary=True)
        return db, cursor
    except Exception as e:
        print(e, flush=True)
        raise Exception("Database under maintenance", 500)


##############################
def no_cache(view):
    @wraps(view)
    def no_cache_view(*args, **kwargs):
        response = make_response(view(*args, **kwargs))
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    return no_cache_view


##############################
USER_FIRST_NAME_MIN = 2
USER_FIRST_NAME_MAX = 20
REGEX_USER_FIRST_NAME = f"^.{{{USER_FIRST_NAME_MIN},{USER_FIRST_NAME_MAX}}}$"
def validate_user_first_name():
    user_first_name = request.form.get("user_first_name", "").strip()
    if not re.match(REGEX_USER_FIRST_NAME, user_first_name):
        raise Exception("company_exception user_first_name")
    return user_first_name


##############################
USER_LAST_NAME_MIN = 2
USER_LAST_NAME_MAX = 20
REGEX_USER_LAST_NAME = f"^.{{{USER_LAST_NAME_MIN},{USER_LAST_NAME_MAX}}}$"
def validate_user_last_name():
    user_last_name = request.form.get("user_last_name", "").strip()
    if not re.match(REGEX_USER_LAST_NAME, user_last_name):
        raise Exception("company_exception user_last_name")
    return user_last_name

##############################
REGEX_USER_EMAIL = "^(([^<>()[\]\\.,;:\s@\"]+(\.[^<>()[\]\\.,;:\s@\"]+)*)|(\".+\"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$"
def validate_user_email():
    user_email = request.form.get("user_email", "").strip()
    if not re.match(REGEX_USER_EMAIL, user_email):
        raise Exception("company_exception user_email")
    return user_email

##############################
USER_PASSWORD_MIN = 8
USER_PASSWORD_MAX = 50
REGEX_USER_PASSWORD = f"^.{{{USER_PASSWORD_MIN},{USER_PASSWORD_MAX}}}$"
def validate_user_password():
    user_password = request.form.get("user_password", "").strip()
    if not re.match(REGEX_USER_PASSWORD, user_password):
        raise Exception("company_exception user_password")
    return user_password

##############################
DESTINATION_PK_LENGTH = 32
REGEX_DESTINATION_PK = f"^[a-f0-9]{{{DESTINATION_PK_LENGTH}}}$"

DESTINATION_NAME_MIN = 2
DESTINATION_NAME_MAX = 60
REGEX_DESTINATION_NAME = f"^.{{{DESTINATION_NAME_MIN},{DESTINATION_NAME_MAX}}}$"

DESTINATION_COUNTRY_MIN = 2
DESTINATION_COUNTRY_MAX = 60
REGEX_DESTINATION_COUNTRY = f"^.{{{DESTINATION_COUNTRY_MIN},{DESTINATION_COUNTRY_MAX}}}$"

DESTINATION_CITY_MIN = 2
DESTINATION_CITY_MAX = 60
REGEX_DESTINATION_CITY = f"^.{{{DESTINATION_CITY_MIN},{DESTINATION_CITY_MAX}}}$"

REGEX_DESTINATION_DATE = r"^\d{4}-\d{2}-\d{2}$"
REGEX_DESTINATION_BUDGET = r"^\d{1,7}(\.\d{1,2})?$"
REGEX_DESTINATION_RATING = r"^[1-5]$"

DESTINATION_NOTES_MIN = 0
DESTINATION_NOTES_MAX = 500
REGEX_DESTINATION_NOTES = f"^.{{{DESTINATION_NOTES_MIN},{DESTINATION_NOTES_MAX}}}$"

DESTINATION_TYPES = [
    "beach",
    "city",
    "mountain",
    "roadtrip",
    "nature",
    "culture"
]

def validate_destination_pk(raw_pk=None):
    destination_pk = (raw_pk or "").strip()
    if not re.match(REGEX_DESTINATION_PK, destination_pk):
        raise Exception("company_exception destination_pk")
    return destination_pk

def validate_destination_name():
    destination_name = request.form.get("destination_name", "").strip()
    if not re.match(REGEX_DESTINATION_NAME, destination_name):
        raise Exception("company_exception destination_name")
    return destination_name

def validate_destination_country():
    destination_country = request.form.get("destination_country", "").strip()
    if not re.match(REGEX_DESTINATION_COUNTRY, destination_country):
        raise Exception("company_exception destination_country")
    return destination_country

def validate_destination_city():
    destination_city = request.form.get("destination_city", "").strip()
    if not re.match(REGEX_DESTINATION_CITY, destination_city):
        raise Exception("company_exception destination_city")
    return destination_city

def validate_destination_start_date():
    destination_start_date = request.form.get("destination_start_date", "").strip()
    if not re.match(REGEX_DESTINATION_DATE, destination_start_date):
        raise Exception("company_exception destination_start_date")
    return destination_start_date

def validate_destination_end_date():
    destination_end_date = request.form.get("destination_end_date", "").strip()
    if not re.match(REGEX_DESTINATION_DATE, destination_end_date):
        raise Exception("company_exception destination_end_date")
    return destination_end_date

def validate_destination_budget():
    destination_budget = request.form.get("destination_budget", "").strip()
    if not re.match(REGEX_DESTINATION_BUDGET, destination_budget):
        raise Exception("company_exception destination_budget")
    return destination_budget

def validate_destination_rating():
    destination_rating = request.form.get("destination_rating", "").strip()
    if not re.match(REGEX_DESTINATION_RATING, destination_rating):
        raise Exception("company_exception destination_rating")
    return destination_rating

def validate_destination_type():
    destination_type = request.form.get("destination_type", "").strip().lower()
    if destination_type not in DESTINATION_TYPES:
        raise Exception("company_exception destination_type")
    return destination_type

def validate_destination_notes():
    destination_notes = request.form.get("destination_notes", "").strip()
    if not re.match(REGEX_DESTINATION_NOTES, destination_notes):
        raise Exception("company_exception destination_notes")
    return destination_notes