from pathlib import Path
from flask import send_from_directory
import util
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

BASE_DIR = Path(__file__).resolve().parent.parent
CLIENT_DIR = BASE_DIR / "client"


util.reload_model()

@app.route("/")
def home():
    return send_from_directory(CLIENT_DIR, "app.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(CLIENT_DIR, path)


@app.route("/api/locations", methods=["GET"])
def api_locations():
    if util.load_error:
        return jsonify({"error": "Model load failed.", "details": util.load_error}), 500
    return jsonify({"locations": util.location_names})


@app.route("/api/predict", methods=["POST"])
def api_predict():
    if util.load_error:
        return jsonify({"error": "Model is not available.", "details": util.load_error}), 500

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    total_sqft = data.get("total_sqft")
    bath = data.get("bath")
    bhk = data.get("bhk")
    location = data.get("location")

    try:
        total_sqft = float(total_sqft)
        bath = float(bath)
        bhk = float(bhk)

        if total_sqft <= 0 or bath <= 0 or bhk <= 0:
            raise ValueError("Total area, bathroom count, and BHK must be greater than zero.")

        predicted_value = util.make_prediction(total_sqft, bath, bhk, location)
        return jsonify({"predicted_value": predicted_value})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": "Unable to generate a prediction.", "details": str(exc)}), 500


@app.route("/api/upload", methods=["POST"])
def api_upload():
    model_file = request.files.get("model_file")
    columns_file = request.files.get("columns_file")

    try:
        if not model_file or not model_file.filename:
            raise ValueError("Please choose a model file to upload.")
        if not columns_file or not columns_file.filename:
            raise ValueError("Please choose a columns.json file to upload.")

        util.save_uploaded_file(model_file, util.MODEL_FILE)
        util.save_uploaded_file(columns_file, util.COLUMNS_FILE)
        util.reload_model()

        if util.load_error:
            raise RuntimeError(util.load_error)

        return jsonify({"message": "Model and columns uploaded successfully. Prediction model reloaded."})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Upload failed: {exc}"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
