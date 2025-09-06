from flask import Flask, render_template, request, jsonify, send_file
import numpy as np
import sounddevice as sd
import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt
import os
app = Flask(__name__)

if not os.path.exists("static"):
    os.makedirs("static")

FREQUENCIES = [20, 40, 60, 80, 100, 150, 200, 250]

# Store results globally
test_results = {"left": {}, "right": {}}

# Function to generate tone
def generate_tone(frequency, duration=2.0):
    samplerate = 44100
    t = np.linspace(0, duration, int(samplerate * duration), endpoint=False)
    tone = 0.5 * np.sin(2 * np.pi * frequency * t)
    return tone

# API to play sound
@app.route('/play_sound', methods=['POST'])
def play_sound():
    data = request.json
    frequency = data.get('frequency')
    ear = data.get('ear')

    tone = generate_tone(frequency)

    if ear == "left":
        stereo_tone = np.column_stack((tone, np.zeros_like(tone)))
    elif ear == "right":
        stereo_tone = np.column_stack((np.zeros_like(tone), tone))
    else:
        stereo_tone = np.column_stack((tone, tone))

    sd.play(stereo_tone, samplerate=44100)
    sd.wait()

    return jsonify({"message": "Sound played", "frequency": frequency, "ear": ear})


# API to receive hearing test results
@app.route('/submit_results', methods=['POST'])
def submit_results():
    global test_results  # Allow function to modify global variable
    data = request.json
    left_ear_results = {int(k): int(v) for k, v in data.get('leftEar', {}).items()}
    right_ear_results = {int(k): int(v) for k, v in data.get('rightEar', {}).items()}

    test_results["left"] = left_ear_results
    test_results["right"] = right_ear_results

    # Analyze results and generate recommendations
    recommendations = []
    if sum(left_ear_results.values()) < len(left_ear_results) / 2:
        recommendations.append("Consider seeing an audiologist for your left ear.")
    if sum(right_ear_results.values()) < len(right_ear_results) / 2:
        recommendations.append("Consider seeing an audiologist for your right ear.")

    return jsonify({"recommendations": recommendations})

# API to generate and serve the hearing test plot
@app.route("/plot")
def generate_plot():
    plot_path = "static/plot.png"

    # Use actual hearing test results
    left_values = list(test_results["left"].values())
    right_values = list(test_results["right"].values())
    frequencies = list(test_results["left"].keys())  

    if not frequencies:
        return jsonify({"error": "No hearing test data available"}), 400

    # Create the plot
    plt.figure(figsize=(6, 4))
    plt.bar(np.arange(len(frequencies)) - 0.2, left_values, width=0.4, label="Left Ear", color="blue")
    plt.bar(np.arange(len(frequencies)) + 0.2, right_values, width=0.4, label="Right Ear", color="red")
    plt.xticks(ticks=np.arange(len(frequencies)), labels=frequencies)
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Hearing Response")
    plt.title("Hearing Test Results")
    plt.legend()

    # Save and serve the plot
    plt.savefig(plot_path)
    plt.close()
    return send_file(plot_path, mimetype="image/png")

# Serve frontend
@app.route('/')
def index():
    return render_template("index.html")

if __name__ == '__main__':
    app.run(debug=True)
