from flask import Flask,request,jsonify

app=Flask(__name__)

@app.route("/multiply")
def multiply():

    a=int(request.args.get("a"))
    b=int(request.args.get("b"))
    print("run multiply in c++")
    return jsonify({"result":a*b})

app.run(port=9001)