from flask import Flask, render_template, request, jsonify
import threading, time, random

app = Flask(__name__)

state = {"car0": "idle", "car1": "idle", "station": "free"}

# --------------------------
# 1. Dekker’s Algorithm
# --------------------------
def dekker():
    flag = [False, False]
    turn = 0

    def car(car_id):
        nonlocal turn
        other = 1 - car_id
        time.sleep(random.uniform(0, 1))

        flag[car_id] = True
        while flag[other]:
            if turn != car_id:
                flag[car_id] = False
                state[f"car{car_id}"] = "waiting"
                while turn != car_id:
                    pass
                flag[car_id] = True

        # Critical section
        state[f"car{car_id}"] = "charging"
        state["station"] = f"car{car_id}"
        time.sleep(random.uniform(1, 2))

        turn = other
        flag[car_id] = False
        state[f"car{car_id}"] = "done"
        state["station"] = "free"

    threads = [threading.Thread(target=car, args=(i,)) for i in range(2)]
    for t in threads: t.start()
    for t in threads: t.join()

# --------------------------
# 2. Peterson’s Algorithm
# --------------------------
def peterson():
    flag = [False, False]
    turn = 0

    def car(car_id):
        nonlocal turn
        other = 1 - car_id
        time.sleep(random.uniform(0, 1))

        flag[car_id] = True
        turn = other
        while flag[other] and turn == other:
            state[f"car{car_id}"] = "waiting"

        state[f"car{car_id}"] = "charging"
        state["station"] = f"car{car_id}"
        time.sleep(random.uniform(1, 2))

        flag[car_id] = False
        state[f"car{car_id}"] = "done"
        state["station"] = "free"

    threads = [threading.Thread(target=car, args=(i,)) for i in range(2)]
    for t in threads: t.start()
    for t in threads: t.join()

# --------------------------
# 3. Lamport’s Bakery Algorithm
# --------------------------
def bakery():
    choosing = [False, False]
    number = [0, 0]

    def car(car_id):
        nonlocal number, choosing
        other = 1 - car_id
        time.sleep(random.uniform(0, 1))

        choosing[car_id] = True
        number[car_id] = 1 + max(number)
        choosing[car_id] = False

        while choosing[other]:
            pass
        while number[other] != 0 and (number[other], other) < (number[car_id], car_id):
            state[f"car{car_id}"] = "waiting"

        state[f"car{car_id}"] = "charging"
        state["station"] = f"car{car_id}"
        time.sleep(random.uniform(1, 2))

        number[car_id] = 0
        state[f"car{car_id}"] = "done"
        state["station"] = "free"

    threads = [threading.Thread(target=car, args=(i,)) for i in range(2)]
    for t in threads: t.start()
    for t in threads: t.join()

# --------------------------
# Flask Routes
# --------------------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/run/<algo>")
def run(algo):
    global state
    state = {"car0": "idle", "car1": "idle", "station": "free"}

    if algo == "dekker":
        threading.Thread(target=dekker, daemon=True).start()
    elif algo == "peterson":
        threading.Thread(target=peterson, daemon=True).start()
    elif algo == "bakery":
        threading.Thread(target=bakery, daemon=True).start()

    return jsonify({"status": "started", "algo": algo})

@app.route("/status")
def status():
    return jsonify(state)

if __name__ == "__main__":
    app.run(debug=True)