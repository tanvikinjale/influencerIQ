import re
import spacy
import pandas as pd

# Load the dataset again (clean version)
df = pd.read_csv("comments_raw_copy.csv")

# === 1. Drop missing and duplicate comments ===
df = df.dropna(subset=['Comment'])
df = df.drop_duplicates(subset=['Comment'])
print("After cleaning missing & duplicates:", df.shape)

# === 2. Initialize spaCy English model ===
nlp = spacy.load("en_core_web_sm", disable=["parser", "ner"])

# === 3. Cleaning function ===
def clean_and_lemmatize(text):
    # Lowercase
    text = text.lower()
    # Remove HTML tags
    text = re.sub(r'<.*?>', ' ', text)
    # Remove URLs
    text = re.sub(r'http\S+|www\S+|https\S+', ' ', text)
    # Remove special symbols and punctuation (keep alphabets & spaces)
    text = re.sub(r'[^a-z\s]', ' ', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Lemmatize and remove stop words
    doc = nlp(text)
    tokens = [token.lemma_ for token in doc if not token.is_stop and token.lemma_.strip()]
    return " ".join(tokens)

# === 4. Apply cleaning & lemmatization ===
print("\nCleaning and lemmatizing comments... (this may take a few minutes)")
df["Cleaned_Comment"] = df["Comment"].apply(clean_and_lemmatize)

# === 5. Save cleaned dataset ===
df.to_csv("comments_cleaned.csv", index=False)

print("\n✅ Cleaning complete!")
print("New dataset shape:", df.shape)
print("Saved as 'comments_cleaned.csv'")
print("\nSample cleaned comments:")
print(df[['Comment', 'Cleaned_Comment', 'Sentiment']].head(5))
