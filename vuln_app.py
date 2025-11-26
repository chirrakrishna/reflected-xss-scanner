from flask import Flask, request

app = Flask(__name__)

@app.route("/test")
def test():
    q = request.args.get("q", "")
    return f"<h1>You sent: {q}</h1>"

app.run(host="127.0.0.1", port=5000, debug=True)
