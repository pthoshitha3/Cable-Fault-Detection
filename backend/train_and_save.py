import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

np.random.seed(42)
data = []
samples_per_class = 500

def get_temp():
    return round(np.random.uniform(22.0, 35.0), 2)

for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.0, 0.49), 3), round(np.random.uniform(0.0, 0.049), 4), round(np.random.uniform(0, 299), 1), get_temp(), 0])
for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.50, 0.69), 3), round(np.random.uniform(0.05, 0.199), 4), round(np.random.uniform(300, 599), 1), get_temp(), 1])
for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.70, 0.84), 3), round(np.random.uniform(0.20, 0.499), 4), round(np.random.uniform(600, 999), 1), get_temp(), 2])
for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.85, 1.0), 3), round(np.random.uniform(0.50, 1.2), 4), round(np.random.uniform(1000, 1600), 1), get_temp(), 3])

df = pd.DataFrame(data, columns=["Si", "Tr", "Strain", "Temp", "RiskLevel"]).sample(frac=1).reset_index(drop=True)
X = df[["Si", "Tr", "Strain", "Temp"]].values
y = df["RiskLevel"].values

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestClassifier(n_estimators=10, max_depth=5, random_state=42)
model.fit(X_train, y_train)
print(f"Random Forest Accuracy: {accuracy_score(y_test, model.predict(X_test)) * 100:.2f}%")

# Save for FastAPI backend
os.makedirs("backend", exist_ok=True)
joblib.dump(model, os.path.join("backend", "rf_model.pkl"))
print("Saved backend/rf_model.pkl")

# Also export C++ header for ESP32 if micromlgen is installed
try:
    from micromlgen import port
    header_path = os.path.join("2_esp32_firmware", "include", "model.h")
    os.makedirs(os.path.dirname(header_path), exist_ok=True)
    with open(header_path, "w") as f:
        f.write(port(model))
    print(f"Exported {header_path}")
except ImportError:
    print("micromlgen not installed; skipped model.h export")
