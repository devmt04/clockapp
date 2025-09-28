from flask import Flask, render_template, jsonify
import helper
import config
import threading
import time

app = Flask(__name__)

# This is the variable you want to change dynamically
current_value = {"data": "0"}

# Use a lock to ensure thread-safety when updating the shared state
lock = threading.Lock()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/data")
def get_data():
    with lock:
        return jsonify(current_value)


def cast():
    while True:
        time.sleep(1)  # change every 1 second (for demo)
        new_answer = helper.broadcast()

        # Only update if the new answer is different
        with lock:
            current_value["data"] = new_answer
            # print(f"Updated value: {new_answer}")


# @app.route('/update/<int:new_value>')
# def update_value(new_value):
#     with lock:
#         current_value["data"] = new_value
#     return f"Value updated to {new_value}"


if __name__ == "__main__":
    helper.execute()

    thread = threading.Thread(target=cast)
    thread.daemon = True
    thread.start()

    app.run(host=config.IP, port=config.PORT, debug=False)
