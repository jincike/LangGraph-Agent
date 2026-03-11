import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify
from observability.logger import setup_logging, get_logger

setup_logging()
app = Flask(__name__)
logger = get_logger(__name__)


@app.route("/multiply")
def multiply():
    a = int(request.args.get("a"))
    b = int(request.args.get("b"))
    logger.info(f"multiply called in Server, with a={a}, b={b}")
    return jsonify({"result": a * b})


app.run(port=9001)
