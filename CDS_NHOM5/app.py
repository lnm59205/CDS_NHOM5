import os
import subprocess
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "datasets", "test")
IMAGE_DIR = os.path.join(DATASET_DIR, "image")
CLOTH_DIR = os.path.join(DATASET_DIR, "cloth")
PAIR_FILE = os.path.join(BASE_DIR, "datasets", "test_pairs.txt")
RESULTS_DIR = os.path.join(BASE_DIR, "results", "VITON-HD")

os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(CLOTH_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

@app.route("/")
def index():
    return app.send_static_file("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    person = request.files["person"]
    cloth = request.files["cloth"]

    # Lưu file upload
    person_name = person.filename
    cloth_name = cloth.filename
    person.save(os.path.join(IMAGE_DIR, person_name))
    cloth.save(os.path.join(CLOTH_DIR, cloth_name))

    # Reset test_pairs.txt để chỉ chứa 1 cặp mới nhất
    with open(PAIR_FILE, "w") as f:
        f.write(f"{person_name} {cloth_name}\n")

    # Chạy test.py
    cmd = [
        "python", "test.py",
        "--name", "VITON-HD",
        "--dataset_dir", os.path.join(BASE_DIR, "datasets"),
        "--dataset_list", "test_pairs.txt",
        "--checkpoint_dir", os.path.join(BASE_DIR, "checkpoints"),
        "--save_dir", os.path.join(BASE_DIR, "results"),
    ]
    subprocess.run(cmd, cwd=BASE_DIR)

    # Trả kết quả
    result_name = f"{person_name.split('_')[0]}_{cloth_name}"
    return jsonify({"result": f"/results/{result_name}"})

@app.route("/results/<path:filename>")
def serve_result(filename):
    return send_from_directory(RESULTS_DIR, filename)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
