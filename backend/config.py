import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "MEDISCAN_DB_URI",
        "mysql+pymysql://root:Akash%402119@localhost/mediscan_ai"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv(
        "MEDISCAN_JWT_SECRET",
        "CHANGE_THIS_TO_A_RANDOM_SECRET_KEY"
    )
