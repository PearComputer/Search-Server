"""
Minimal DuckDuckGo search API.

Install:  pip install flask ddgs
Run:      python search_server.py [--port 5001] [--host 127.0.0.1]
Use:      http://localhost:5000/?q=python+flask   (or /search?q=...)
"""

import argparse

from flask import Flask, jsonify, request
from ddgs import DDGS

app = Flask(__name__)


@app.after_request
def add_cors_headers(response):
    # Allow requests from any origin, with any headers and methods
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response


@app.route("/", methods=["GET", "OPTIONS"])
@app.route("/search", methods=["GET", "OPTIONS"])
def search():
    # Answer CORS preflight requests
    if request.method == "OPTIONS":
        return "", 204

    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Missing required query parameter 'q'"}), 400

    try:
        max_results = int(request.args.get("max_results", 10))
        results = DDGS().text(query, max_results=max_results)
        return jsonify({"query": query, "results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DuckDuckGo search API")
    parser.add_argument("--port", type=int, default=5000, help="port to listen on (default: 5000)")
    parser.add_argument("--host", default="0.0.0.0", help="host to bind (default: 0.0.0.0)")
    args = parser.parse_args()
    app.run(host=args.host, port=args.port)
