from flask import Flask,request,jsonify

app=Flask(__name__)

@app.route("/add")
def add():

    a=int(request.args.get("a"))
    b=int(request.args.get("b"))

    return jsonify({"result":a+b})

app.run(port=9000)