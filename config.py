class Config:
    SECRET_KEY = "supersecretkey"
    SQLALCHEMY_DATABASE_URI = "sqlite:///healthcare.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False