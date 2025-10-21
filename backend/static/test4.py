import re
import pandas as pd
from ftfy import fix_text
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0  # make langdetect deterministic

# Load cleaned dataset
df = pd.read_csv("comments_cleaned.csv")

def extra_clean(text):
    # Fix text encoding (mojibake)
    text = fix_text(text)
    # Remove any non-ascii / leftover accented junk
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# Apply encoding fix
df["Cleaned_Comment"] = df["Cleaned_Comment"].astype(str).apply(extra_clean)

# Optional: filter non-English
def is_english(text):
    try:
        return detect(text) == "en"
    except:
        return False

df = df[df["Cleaned_Comment"].apply(is_english)]

# Reset index and save again
df = df.reset_index(drop=True)
df.to_csv("comments_cleaned_v2.csv", index=False)

print("✅ Enhanced cleaning done!")
print("Remaining rows:", df.shape[0])
print("Sample cleaned comments:")
print(df["Cleaned_Comment"].head(10))
