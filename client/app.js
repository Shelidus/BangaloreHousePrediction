const apiBase = "/api";
const alertContainer = document.getElementById("alert-container");
const predictForm = document.getElementById("predict-form");
const uploadForm = document.getElementById("upload-form");
const predictionOutput = document.getElementById("prediction-output");
const locationSelect = document.getElementById("location");

function clearAlerts() {
  alertContainer.innerHTML = "";
}

function showAlert(message, type = "error") {
  const alert = document.createElement("div");
  alert.className = `alert alert-${type}`;
  alert.textContent = message;
  alertContainer.appendChild(alert);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function updatePrediction(value) {
  if (value === null) {
    predictionOutput.textContent = "Complete the form and submit to see your predicted cost.";
    predictionOutput.classList.add("empty-state");
    return;
  }

  predictionOutput.textContent = `₹ ${value}`;
  predictionOutput.classList.remove("empty-state");
}

function setLocationOptions(locations) {
  locationSelect.innerHTML = "<option value=\"\">Choose a location</option>";

  locations.forEach((location) => {
    const option = document.createElement("option");
    option.value = location;
    option.textContent = location
      .split(" ")
      .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
      .join(" ");
    locationSelect.appendChild(option);
  });
}

async function fetchLocations() {
  try {
    const response = await fetch(`${apiBase}/locations`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Unable to load location options.");
    }

    setLocationOptions(data.locations || []);
  } catch (error) {
    showAlert(error.message || "Could not load locations.", "error");
  }
}

async function handlePredict(event) {
  event.preventDefault();
  clearAlerts();
  updatePrediction(null);

  const formData = new FormData(predictForm);
  const payload = {
    total_sqft: formData.get("total_sqft"),
    bath: formData.get("bath"),
    bhk: formData.get("bhk"),
    location: formData.get("location"),
  };

  try {
    const response = await fetch(`${apiBase}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Prediction request failed.");
    }

    updatePrediction(data.predicted_value);
  } catch (error) {
    showAlert(error.message || "Unable to generate a prediction.", "error");
  }
}

async function handleUpload(event) {
  event.preventDefault();
  clearAlerts();
  updatePrediction(null);

  const formData = new FormData(uploadForm);

  try {
    const response = await fetch(`${apiBase}/upload`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Upload request failed.");
    }

    showAlert(data.message || "Uploaded successfully.", "success");
    await fetchLocations();
  } catch (error) {
    showAlert(error.message || "Model upload failed.", "error");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  fetchLocations();
  predictForm.addEventListener("submit", handlePredict);
  uploadForm.addEventListener("submit", handleUpload);
});
