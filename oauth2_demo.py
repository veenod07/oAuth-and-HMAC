from flask import Flask, request, redirect, jsonify, session, url_for
import requests

app = Flask(__name__)
app.config['SERVER_NAME'] = '127.0.0.1:5000'
app.secret_key = "my_demo_secret"

# Mock Authorization Server
OAUTH_SERVER = "http://127.0.0.1:5000"
CLIENT_ID = "demo-client"
CLIENT_SECRET = "demo-secret"
REDIRECT_URI = "http://127.0.0.1:5000/callback"

TOKENS = {}  # mock token storage

@app.route("/")
def home():
    return """
        <h3>OAuth2 Demo</h3>
        <a href='/login'>Login with OAuth2</a>
    """

@app.route("/login")
def login():
    # Step 1: Redirect to authorization page
    return redirect(f"/authorize?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&response_type=code")

@app.route("/authorize")
def authorize():
    client_id = request.args.get("client_id")
    redirect_uri = request.args.get("redirect_uri")

    # Step 2: User approves (auto approve in demo)
    code = "authcode123"
    return redirect(f"{redirect_uri}?code={code}")

@app.route("/callback")
def callback():
    # Step 3: Exchange code for token
    code = request.args.get("code")
    if code != "authcode123":
        return "Invalid code", 400

    # Step 4: Generate token
    token = "access_token_abc123"
    TOKENS[token] = {"user": "Vinod", "scope": "read_profile"}
    session["access_token"] = token
    return redirect("/profile")

@app.route("/profile")
def profile():
    token = session.get("access_token")
    if not token or token not in TOKENS:
        return redirect("/login")

    user_info = TOKENS[token]
    return jsonify({"status": "success", "user": user_info})

if __name__ == "__main__":
    print("🚀 OAuth2 demo running on http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
