import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score, roc_curve
import matplotlib.pyplot as plt
import joblib

# --------------------------------------------------------
# 1. Create Sample HR Dataset (Replace this with your HRMS CSV)
# --------------------------------------------------------
data = {
    "age": [25, 32, 45, 29, 41, 36, 28, 50, 26, 39],
    "gender": ["M","F","F","M","M","F","M","F","M","F"],
    "department": ["IT","HR","Sales","IT","Finance","HR","Finance","Sales","IT","Sales"],
    "education": ["Bachelors","Masters","Bachelors","Diploma","Masters","Bachelors","Bachelors","MBA","Diploma","MBA"],
    "salary": [35000,45000,50000,30000,70000,40000,32000,55000,28000,60000],
    "years_at_company": [1,5,10,2,8,6,1,12,2,7],
    "overtime": ["Yes","No","Yes","Yes","No","No","Yes","Yes","No","No"],
    "attrition": [1,0,0,1,0,0,1,0,1,0]  # 1 = will leave, 0 = stays
}

df = pd.DataFrame(data)
print(" HR Data Loaded")
print(df.head())

# --------------------------------------------------------
# 2. Features & Target
# --------------------------------------------------------
X = df.drop("attrition", axis=1)
y = df["attrition"]

# --------------------------------------------------------
# 3. Train Test Split
# --------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)

# --------------------------------------------------------
# 4. Preprocessing (Encoding + Scaling)
# --------------------------------------------------------
categorical_features = ["gender", "department", "education", "overtime"]
numeric_features = ["age", "salary", "years_at_company"]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
    ]
)

# --------------------------------------------------------
# 5. Build Model Pipeline
# --------------------------------------------------------
pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("model", RandomForestClassifier(n_estimators=200, random_state=42))
])

# --------------------------------------------------------
# 6. Train Model
# --------------------------------------------------------
pipeline.fit(X_train, y_train)
print("\n Model Trained Successfully")

# --------------------------------------------------------
# 7. Evaluate Model on Test Data
# --------------------------------------------------------
y_pred = pipeline.predict(X_test)
y_proba = pipeline.predict_proba(X_test)[:,1]

print("\n Test Accuracy:", accuracy_score(y_test, y_pred))
print("\n Classification Report:")
print(classification_report(y_test, y_pred))

print("\n Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\n ROC AUC Score:", roc_auc_score(y_test, y_proba))

# ROC Curve
fpr, tpr, _ = roc_curve(y_test, y_proba)
plt.plot(fpr, tpr)
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("HR Attrition Prediction - ROC Curve")
plt.grid(True)
plt.show()

# --------------------------------------------------------
# 8. Save Model
# --------------------------------------------------------
joblib.dump(pipeline, "hr_attrition_model.joblib")
print("\n Model saved as hr_attrition_model.joblib")

# --------------------------------------------------------
# 9. Predict for New Employees
# --------------------------------------------------------
new_employee = pd.DataFrame([{
    "age": 27,
    "gender": "M",
    "department": "IT",
    "education": "Bachelors",
    "salary": 38000,
    "years_at_company": 1,
    "overtime": "Yes"
}])

pred_prob = pipeline.predict_proba(new_employee)[0][1]
pred_class = pipeline.predict(new_employee)[0]

print("\n New Employee Prediction:")
print("Attrition Probability:", round(pred_prob, 3))
print("Will Leave (1) or Stay (0):", pred_class)
