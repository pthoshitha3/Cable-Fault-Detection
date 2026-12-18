import numpy as np
import pandas as pd

np.random.seed(42)
data = []
samples_per_class = 500

def get_temp():
    return round(np.random.uniform(22.0, 35.0), 2)

# 0 = Stable
for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.0, 0.49), 3), round(np.random.uniform(0.0, 0.049), 4), round(np.random.uniform(0, 299), 1), get_temp(), 0])

# 1 = Watch
for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.50, 0.69), 3), round(np.random.uniform(0.05, 0.199), 4), round(np.random.uniform(300, 599), 1), get_temp(), 1])

# 2 = Warning
for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.70, 0.84), 3), round(np.random.uniform(0.20, 0.499), 4), round(np.random.uniform(600, 999), 1), get_temp(), 2])

# 3 = Critical
for _ in range(samples_per_class):
    data.append([round(np.random.uniform(0.85, 1.0), 3), round(np.random.uniform(0.50, 1.2), 4), round(np.random.uniform(1000, 1600), 1), get_temp(), 3])

df = pd.DataFrame(data, columns=["Si", "Tr", "Strain", "Temp", "RiskLevel"])
df = df.sample(frac=1).reset_index(drop=True)
df.to_csv("soil_cable_data.csv", index=False)
print("Saved soil_cable_data.csv successfully!")
print(df.head())
