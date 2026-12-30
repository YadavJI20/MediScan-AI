from flask import Blueprint, request

from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)

from database.db import db
from models.user import User

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


auth_bp = Blueprint(
    "auth",
    __name__
)


# ======================================================
# REGISTER
# ======================================================

@auth_bp.route(
    "/register",
    methods=["POST"]
)
def register():

    data = request.get_json(
        silent=True
    )


    if not data:

        return {
            "status": "error",
            "message": "Request body is required"
        }, 400


    name = data.get("name")
    email = data.get("email")
    password = data.get("password")


    # --------------------------------------------------
    # REQUIRED FIELDS
    # --------------------------------------------------

    if not name or not email or not password:

        return {
            "status": "error",
            "message":
                "Name, email and password are required"
        }, 400


    # --------------------------------------------------
    # CLEAN INPUT
    # --------------------------------------------------

    name = name.strip()

    email = email.strip().lower()


    # --------------------------------------------------
    # EMPTY CHECK
    # --------------------------------------------------

    if not name or not email:

        return {
            "status": "error",
            "message":
                "Name and email cannot be empty"
        }, 400


    # --------------------------------------------------
    # PASSWORD LENGTH
    # --------------------------------------------------

    if len(password) < 6:

        return {
            "status": "error",
            "message":
                "Password must contain at least 6 characters"
        }, 400


    # --------------------------------------------------
    # DUPLICATE EMAIL
    # --------------------------------------------------

    existing_user = User.query.filter_by(
        email=email
    ).first()


    if existing_user:

        return {
            "status": "error",
            "message":
                "Email already registered"
        }, 409


    try:

        # ----------------------------------------------
        # HASH PASSWORD
        # ----------------------------------------------

        hashed_password = (
            generate_password_hash(password)
        )


        # ----------------------------------------------
        # CREATE USER
        # ----------------------------------------------

        new_user = User(
            name=name,
            email=email,
            password=hashed_password
        )


        db.session.add(new_user)

        db.session.commit()


        return {
            "status": "success",
            "message":
                "User registered successfully"
        }, 201


    except Exception as e:

        db.session.rollback()

        print(
            "Registration error:",
            e
        )

        return {
            "status": "error",
            "message":
                "Registration failed"
        }, 500


# ======================================================
# LOGIN
# ======================================================

@auth_bp.route(
    "/login",
    methods=["POST"]
)
def login():

    data = request.get_json(
        silent=True
    )


    if not data:

        return {
            "status": "error",
            "message":
                "Request body is required"
        }, 400


    email = data.get("email")

    password = data.get("password")


    # --------------------------------------------------
    # REQUIRED FIELDS
    # --------------------------------------------------

    if not email or not password:

        return {
            "status": "error",
            "message":
                "Email and password are required"
        }, 400


    email = email.strip().lower()


    # --------------------------------------------------
    # FIND USER
    # --------------------------------------------------

    user = User.query.filter_by(
        email=email
    ).first()


    if not user:

        return {
            "status": "error",
            "message":
                "Invalid email or password"
        }, 401


    # --------------------------------------------------
    # PASSWORD CHECK
    # --------------------------------------------------

    if not check_password_hash(
        user.password,
        password
    ):

        return {
            "status": "error",
            "message":
                "Invalid email or password"
        }, 401


    # --------------------------------------------------
    # JWT TOKEN
    # --------------------------------------------------

    access_token = create_access_token(
        identity=str(user.id)
    )


    return {
        "status": "success",
        "message": "Login successful",
        "access_token": access_token,
        "user_id": user.id,
        "name": user.name
    }, 200


# ======================================================
# PROFILE
# ======================================================

@auth_bp.route(
    "/profile",
    methods=["GET"]
)
@jwt_required()
def profile():

    user_id = get_jwt_identity()


    user = User.query.get(
        user_id
    )


    if not user:

        return {
            "status": "error",
            "message":
                "User not found"
        }, 404


    return {
        "status": "success",

        "user": {

            "id": user.id,

            "name": user.name,

            "email": user.email

        }

    }, 200