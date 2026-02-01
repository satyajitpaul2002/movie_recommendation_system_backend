SECRET_KEY = "a-string-secret-at-least-256-bits-long"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 300
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:Satya%402002@localhost:3306/project"
GOOGLE_CLIENT_ID = "85320192003-o3opkohavqo3sbubfciaq901p4dsvbp2.apps.googleusercontent.com"

GOOGLE_CLIENT_SECRET = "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"

REDIRECT_URI = "http://127.0.0.1:8000/auth/callback" 

SCOPE = ["openid", "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/userinfo.email"]

AUTHORIZATION_BASE_URL = "https://accounts.google.com/o/oauth2/v2/auth"

TOKEN_URL = "https://oauth2.googleapis.com/token"