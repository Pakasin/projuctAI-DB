print("🔥 TRAIN SQLi MODEL START")

import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

# Paths
TRAIN_PATH = "data/sqli_train_sample.csv"
TEST_PATH = "data/sqli_test_sample.csv"

# Load data
print("📥 Loading data...")
train_df = pd.read_csv(TRAIN_PATH)
test_df = pd.read_csv(TEST_PATH)

X_train = train_df["full_query"].astype(str)
y_train = train_df["label"]

X_test = test_df["full_query"].astype(str)
y_test = test_df["label"]

# Vectorizer
print("🔠 Vectorizing...")
vectorizer = TfidfVectorizer(
    ngram_range=(1, 3),
    max_features=20000,
    lowercase=True
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# Model
print("🤖 Training model...")
model = LogisticRegression(
    max_iter=1000,
    n_jobs=-1
)
model.fit(X_train_vec, y_train)

# Evaluate
print("📊 Evaluating...")
y_pred = model.predict(X_test_vec)

print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

# Save model
joblib.dump(model, "sqli_model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("✅ Model saved")
print("🔥 TRAIN SQLi MODEL END")
