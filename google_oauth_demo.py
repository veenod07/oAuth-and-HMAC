from flask import Flask, redirect, request, url_for, session, jsonify
from requests_oauthlib import OAuth2Session
import os

app = Flask(__name__)
app.secret_key = "my_demo_secret"  # for session

# Replace with your credentials from Google Console
CLIENT_ID = "35615695497-oqujooont598vtqfr0khg65lk3mcrsnl.apps.googleusercontent.com"
CLIENT_SECRET = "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"
REDIRECT_URI = "http://127.0.0.1:5000/callback"

# Google's OAuth 2.0 URLs
AUTHORIZATION_BASE_URL = "https://accounts.google.com/o/oauth2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USER_INFO_URL = "https://www.googleapis.com/oauth2/v1/userinfo"

@app.route("/")
def home():
    return '<h3>Google OAuth2 Demo</h3><a href="/login">Login with Google</a>'

@app.route("/login")
def login():
    google = OAuth2Session(
        CLIENT_ID,
        redirect_uri=REDIRECT_URI,
        scope=["https://www.googleapis.com/auth/userinfo.profile", "https://www.googleapis.com/auth/userinfo.email"]
    )
    authorization_url, state = google.authorization_url(
        AUTHORIZATION_BASE_URL,
        access_type="offline", prompt="consent"
    )

    session["oauth_state"] = state
    return redirect(authorization_url)

@app.route("/callback")
def callback():
    google = OAuth2Session(CLIENT_ID, redirect_uri=REDIRECT_URI, state=session["oauth_state"])
    token = google.fetch_token(
        TOKEN_URL,
        client_secret=CLIENT_SECRET,
        authorization_response=request.url,
    )

    session["oauth_token"] = token
    return redirect("/profile")

@app.route("/profile")
def profile():
    google = OAuth2Session(CLIENT_ID, token=session["oauth_token"])
    user_info = google.get(USER_INFO_URL).json()
    return jsonify(user_info)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
