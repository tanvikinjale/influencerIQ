import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer

# === 1. Load cleaned data ===
df = pd.read_csv("comments_cleaned_v2.csv")

# === 2. Split into train (60%) and test (40%) ===
X_train, X_test, y_train, y_test = train_test_split(
    df["Cleaned_Comment"],
    df["Sentiment"],
    test_size=0.4,
    random_state=42,
    stratify=df["Sentiment"]
)
print("Training samples:", len(X_train))
print("Testing samples :", len(X_test))

# === 3. TF-IDF vectorization (unigram + bigram) ===
tfidf = TfidfVectorizer(
    ngram_range=(1,2),
    min_df=3,
    max_df=0.9,
    sublinear_tf=True
)

X_train_tfidf = tfidf.fit_transform(X_train)
X_test_tfidf  = tfidf.transform(X_test)

print("\n✅ TF-IDF vectorization complete.")
print("Vocabulary size:", len(tfidf.vocabulary_))
print("Training matrix shape:", X_train_tfidf.shape)
print("Testing matrix shape :", X_test_tfidf.shape)
