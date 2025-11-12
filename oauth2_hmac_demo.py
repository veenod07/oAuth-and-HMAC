# # file: oauth2_hmac_demo.py
# from flask import Flask, request, jsonify, redirect
# import requests, hmac, hashlib, json, base64

# app = Flask(__name__)

# # --- Mock configuration ---
# CLIENT_ID = "demo_client_id"
# CLIENT_SECRET = "demo_client_secret"
# REDIRECT_URI = "http://localhost:5000/callback"
# BANK_SECRET = b"my_bank_secret_key"

# # Simulated "OAuth2 provider" endpoints (just for demo)
# OAUTH_PROVIDER_TOKEN = "http://localhost:5000/mock_token"
# OAUTH_PROVIDER_AUTHORIZE = "http://localhost:5000/mock_authorize"

# # Store tokens temporarily
# TOKENS = {}

# # -------------------------------------------------
# # STEP 1: Redirect user to Authorization Page
# # -------------------------------------------------
# @app.route("/connect")
# def connect():
#     auth_url = f"{OAUTH_PROVIDER_AUTHORIZE}?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}"
#     return redirect(auth_url)

# # -------------------------------------------------
# # STEP 2: Mock Authorization Page (simulating OAuth provider)
# # -------------------------------------------------
# @app.route("/mock_authorize")
# def mock_authorize():
#     # In real world, user logs in and approves access.
#     # Here we simulate and redirect back with a code.
#     code = "XYZ123"
#     return redirect(f"{REDIRECT_URI}?code={code}")

# # -------------------------------------------------
# # STEP 3: Callback to exchange code for access token
# # -------------------------------------------------
# @app.route("/callback")
# def callback():
#     code = request.args.get("code")
#     print(f"Received code: {code}")

#     # Simulate token exchange (in real world you'd call provider API)
#     token_response = requests.post(OAUTH_PROVIDER_TOKEN, data={
#         "client_id": CLIENT_ID,
#         "client_secret": CLIENT_SECRET,
#         "code": code
#     })
#     token = token_response.json()["access_token"]
#     TOKENS["user"] = token
#     return jsonify({"message": "Access token received", "token": token})

# # -------------------------------------------------
# # STEP 4: Mock Token Endpoint (OAuth provider)
# # -------------------------------------------------
# @app.route("/mock_token", methods=["POST"])
# def mock_token():
#     code = request.form.get("code")
#     if code == "XYZ123":
#         return jsonify({"access_token": "ACCESS_TOKEN_ABC"})
#     return jsonify({"error": "invalid_code"}), 400

# # -------------------------------------------------
# # STEP 5: Fetch data using OAuth token
# # -------------------------------------------------
# @app.route("/get_account")
# def get_account():
#     token = TOKENS.get("user")
#     if not token:
#         return jsonify({"error": "not authorized"}), 401

#     # Normally you'd call external API like:
#     # headers = {"Authorization": f"Bearer {token}"}
#     # res = requests.get("https://api.bank.com/v1/accounts", headers=headers)
#     data = {"account_id": "acc_001", "balance": 5000, "currency": "INR"}
#     return jsonify({"data": data, "token_used": token})

# # -------------------------------------------------
# # STEP 6: HMAC Webhook Verification
# # -------------------------------------------------
# @app.route("/webhook", methods=["POST"])
# def webhook():
#     raw_body = request.get_data()
#     received_sig = request.headers.get("X-Signature")

#     # Compute expected signature
#     expected_sig = hmac.new(BANK_SECRET, raw_body, hashlib.sha256).hexdigest()
#     print("Expected Signature:", expected_sig)

#     if hmac.compare_digest(received_sig, expected_sig):
#         data = json.loads(raw_body)
#         print("✅ Webhook verified:", data)
#         return jsonify({"status": "verified"}), 200
#     else:
#         print("❌ Invalid webhook signature!")
#         return jsonify({"status": "invalid"}), 403
    
#     print("Received Signature:", received_sig)
#     print("Expected Signature:", expected_sig)
#     print("Raw Body:", raw_body)    

# # -------------------------------------------------
# # STEP 7: Test webhook sender (simulating bank)
# # -------------------------------------------------
# @app.route("/send_webhook")
# def send_webhook():
#     payload = json.dumps({"transaction_id": "tx123", "amount": 2000})
#     payload_bytes = payload.encode('utf-8')
#     signature = hmac.new(BANK_SECRET, payload_bytes, hashlib.sha256).hexdigest()
#     print("Signature Sent:", signature)

#     # Simulate bank sending a webhook
#     r = requests.post("http://localhost:5000/webhook",
#                       headers={"X-Signature": signature, "Content-Type": "application/json"},
#                       data=payload)
#     try:
#             result = r.json()
#     except Exception:
#             result = {"raw_text": r.text}

#     return jsonify({
#             "bank_response_status": r.status_code,
#             "webhook_result": result
#         })


# # -------------------------------------------------
# if __name__ == "__main__":
#     print("🚀 Running OAuth2 + HMAC demo on http://localhost:5000")
#     app.run(port=5000, debug=True)


from flask import Flask, request, jsonify
import hmac, hashlib, json

app = Flask(__name__)

# 🔒 Shared secret key (same for sender and receiver)
BANK_SECRET = b"my_bank_secret_key"

@app.route("/webhook", methods=["POST"])
def webhook():
    raw_body = request.data
    received_sig = request.headers.get("X-Hub-Signature-256")

    expected_sig = hmac.new(BANK_SECRET, raw_body, hashlib.sha256).hexdigest()

    print("\nReceived Signature:", received_sig)
    print("Expected Signature:", expected_sig)
    print("Raw Body:", raw_body.decode())

    if hmac.compare_digest(received_sig, expected_sig):
        print("✅ Webhook verified:", request.json)
        return jsonify({"status": "verified"}), 200
    else:
        print("❌ Invalid HMAC signature")
        return jsonify({"status": "invalid"}), 403


@app.route("/send_webhook")
def send_webhook():
    import requests
    payload = json.dumps({"transaction_id": "tx123", "amount": 2000})
    signature = hmac.new(BANK_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()

    print("\nSignature Sent:", signature)

    headers = {"X-Hub-Signature-256": signature, "Content-Type": "application/json"}
    response = requests.post("http://127.0.0.1:5000/webhook", headers=headers, data=payload)

    return jsonify({
        "bank_response_status": response.status_code,
        "webhook_result": response.json() if response.content else {}
    })


if __name__ == "__main__":
    print("🚀 Running OAuth2 + HMAC demo on http://localhost:5000")
    app.run(debug=True)
