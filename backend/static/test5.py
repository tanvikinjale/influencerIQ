import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# 1. Load cleaned dataset
df = pd.read_csv("comments_cleaned_v2.csv")  # or comments_cleaned.csv

# 2. Split dataset
X_train_text, X_test_text, y_train, y_test = train_test_split(
    df["Cleaned_Comment"],
    df["Sentiment"],
    test_size=0.4,
    random_state=42,
    stratify=df["Sentiment"]
)

# 3. TF-IDF vectorization
tfidf = TfidfVectorizer(ngram_range=(1,2), min_df=3, max_df=0.9, sublinear_tf=True)
X_train = tfidf.fit_transform(X_train_text)
X_test = tfidf.transform(X_test_text)

# 4. Train Logistic Regression
log_reg = LogisticRegression(max_iter=1000, random_state=42)
log_reg.fit(X_train, y_train)

# 5. Evaluate
y_pred = log_reg.predict(X_test)
print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred))
