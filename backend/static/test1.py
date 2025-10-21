import pandas as pd

# === 1. Load dataset ===
# Replace the path below with your actual CSV filename
df = pd.read_csv("YoutubeCommentsDataSet.csv")

# === 2. Basic info ===
print("Shape of dataset:", df.shape)
print("\nColumn names:", df.columns.tolist())

# === 3. Preview ===
print("\nSample rows:")
print(df.head())

# === 4. Check for missing values ===
print("\nMissing values per column:")
print(df.isnull().sum())

# === 5. Check for duplicate rows ===
print("\nDuplicate rows:", df.duplicated().sum())

# === 6. Sentiment distribution ===
print("\nSentiment distribution:")
print(df['Sentiment'].value_counts())

# === 7. Optional: Save a copy of the raw dataset ===
df.to_csv("comments_raw_copy.csv", index=False)
print("\nA copy of the original dataset has been saved as 'comments_raw_copy.csv'.")
