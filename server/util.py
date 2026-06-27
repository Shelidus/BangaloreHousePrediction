from pathlib import Path
import json
import pickle

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"
MODEL_FILE = ARTIFACTS_DIR / "banglore_home_prices_model.pickle"
COLUMNS_FILE = ARTIFACTS_DIR / "columns.json"
UPLOAD_EXTENSIONS = {".pickle", ".pkl", ".json"}

model = None
data_columns = []
location_names = []
load_error = None


def allowed_extension(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    extension = Path(filename).suffix.lower()
    return extension in UPLOAD_EXTENSIONS


def save_uploaded_file(uploaded_file, destination: Path) -> bool:
    if uploaded_file and uploaded_file.filename:
        if not allowed_extension(uploaded_file.filename):
            raise ValueError("Only .pickle, .pkl, and .json files are allowed.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        uploaded_file.save(destination)
        return True
    return False


def load_model():
    if not MODEL_FILE.exists() or not COLUMNS_FILE.exists():
        raise FileNotFoundError("Could not find model or columns metadata in the server/artifacts folder.")

    with open(COLUMNS_FILE, "r", encoding="utf-8") as fh:
        config = json.load(fh)

    with open(MODEL_FILE, "rb") as fh:
        loaded_model = pickle.load(fh)

    return loaded_model, config.get("data_columns", [])


def reload_model():
    global model, data_columns, location_names, load_error
    try:
        model, data_columns = load_model()
        location_names = sorted(data_columns[3:])
        load_error = None
    except Exception as exc:
        model = None
        data_columns = []
        location_names = []
        load_error = str(exc)


def get_location_index(location: str) -> int:
    if not location:
        return -1

    location = location.strip().lower()
    try:
        return data_columns.index(location)
    except ValueError:
        return -1


def make_prediction(total_sqft: float, bath: float, bhk: float, location: str) -> float:
    if model is None:
        raise RuntimeError("Model is not loaded.")

    if not location:
        raise ValueError("Please choose a location.")

    location_index = get_location_index(location)
    if location_index < 0:
        raise ValueError("Selected location is not valid.")

    x = [0.0] * len(data_columns)
    x[0] = total_sqft
    x[1] = bath
    x[2] = bhk
    x[location_index] = 1.0

    predicted_value = model.predict([x])[0]
    return round(float(predicted_value), 2)
