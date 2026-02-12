print("🔥 PREPARE DATASET FINAL START")

import pandas as pd
import os

DATA_PATH = r"C:\Users\teent\Documents\AI DB\data\dataset.csv"
OUTPUT_DIR = r"C:\Users\teent\Documents\AI DB\data"

MAX_PER_CLASS_TRAIN = 50_000
MAX_PER_CLASS_TEST = 10_000

print("📥 Loading full dataset...")
df = pd.read_csv(
    DATA_PATH,
    usecols=["full_query", "label"],
    dtype={"full_query": str, "label": int}
)

# Split by class
df_0 = df[df["label"] == 0]
df_1 = df[df["label"] == 1]

print("Class 0:", len(df_0))
print("Class 1:", len(df_1))

# Sample
train_0 = df_0.sample(MAX_PER_CLASS_TRAIN, random_state=42)
train_1 = df_1.sample(MAX_PER_CLASS_TRAIN, random_state=42)

test_0 = df_0.drop(train_0.index).sample(MAX_PER_CLASS_TEST, random_state=42)
test_1 = df_1.drop(train_1.index).sample(MAX_PER_CLASS_TEST, random_state=42)

df_train = pd.concat([train_0, train_1]).sample(frac=1, random_state=42)
df_test = pd.concat([test_0, test_1]).sample(frac=1, random_state=42)

df_train.to_csv(os.path.join(OUTPUT_DIR, "sqli_train_sample.csv"), index=False)
df_test.to_csv(os.path.join(OUTPUT_DIR, "sqli_test_sample.csv"), index=False)

print("✅ Final balanced dataset saved")
print("🔥 PREPARE DATASET FINAL END")
