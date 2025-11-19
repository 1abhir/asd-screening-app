import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
import os

# Load CSV
df = pd.read_csv("dataset/toddler_asd.csv")

# Drop unnecessary columns
drop_cols = ["Case_No", "Who completed the test"]
df = df.drop(columns=[c for c in drop_cols if c in df.columns], errors="ignore")

# Target column
target_col = "Class/ASD Traits "

# Separate features and labels
X = df.drop(target_col, axis=1)
y = df[target_col]

# Encode categorical columns
label_encoders = {}
for col in X.columns:
    if X[col].dtype == 'object':
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        label_encoders[col] = le

# Encode target
le_target = LabelEncoder()
y = le_target.fit_transform(y)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train RandomForest model
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# Accuracy
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"Training complete. Accuracy: {acc}")

# Create model folder if not exists
os.makedirs("model", exist_ok=True)

# Save model
joblib.dump(model, "model/asd_model.joblib")
print("Model saved successfully: model/asd_model.joblib")
