import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from micromlgen import port

df = pd.read_csv("soil_cable_data.csv")
X = df[["Si", "Tr", "Strain", "Temp"]].values
y = df["RiskLevel"].values

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=10, max_depth=5, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(f"Model Accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")

c_code = port(model)
output_path = os.path.join("..", "2_esp32_firmware", "include", "model.h")
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w") as f:
    f.write(c_code)

print(f"Exported ESP32 model to: {output_path}")
