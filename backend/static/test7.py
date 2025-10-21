# ----------------------
# Import Libraries
# ----------------------
import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification, DistilBertTokenizerFast, DistilBertForSequenceClassification
from torch.optim import AdamW
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from tqdm import tqdm

# ----------------------
# 1. Load cleaned dataset
# ----------------------
df = pd.read_csv("comments_cleaned_v2.csv")
label_map = {"negative": 0, "neutral": 1, "positive": 2}
df["label"] = df["Sentiment"].map(label_map)

# ----------------------
# 2. Optional: Sarcasm Detection (precompute if needed)
# ----------------------
sarcasm_model_name = "cardiffnlp/twitter-roberta-base-sarcasm"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

try:
    sarcasm_tokenizer = AutoTokenizer.from_pretrained(sarcasm_model_name)
    sarcasm_model = AutoModelForSequenceClassification.from_pretrained(sarcasm_model_name)
    sarcasm_model.to(device)
    sarcasm_model.eval()

    def predict_sarcasm(text):
        inputs = sarcasm_tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128).to(device)
        with torch.no_grad():
            outputs = sarcasm_model(**inputs)
            pred = torch.argmax(outputs.logits, dim=-1).item()
        return pred  # 0=not sarcastic, 1=sarcastic

    print("Predicting sarcasm for each comment... (may take a while)")
    df['sarcasm'] = df['Cleaned_Comment'].apply(predict_sarcasm)

except Exception as e:
    print("⚠️ Sarcasm model not loaded. Continuing without sarcasm feature.")
    df['sarcasm'] = 0  # default no sarcasm

# ----------------------
# 3. Train/Test Split
# ----------------------
train_texts, test_texts, train_labels, test_labels, train_sarc, test_sarc = train_test_split(
    df['Cleaned_Comment'].tolist(),
    df['label'].tolist(),
    df['sarcasm'].tolist(),
    test_size=0.4,
    random_state=42,
    stratify=df['label']
)

# ----------------------
# 4. Tokenization for Sentiment Model
# ----------------------
sent_tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
train_encodings = sent_tokenizer(train_texts, truncation=True, padding=True, max_length=128)
test_encodings  = sent_tokenizer(test_texts, truncation=True, padding=True, max_length=128)

# ----------------------
# 5. Custom Dataset including sarcasm
# ----------------------
class SentimentSarcasmDataset(Dataset):
    def __init__(self, encodings, labels, sarcasm_flags):
        self.encodings = encodings
        self.labels = labels
        self.sarcasm_flags = sarcasm_flags

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx])
        item['sarcasm'] = torch.tensor(self.sarcasm_flags[idx])
        return item

train_dataset = SentimentSarcasmDataset(train_encodings, train_labels, train_sarc)
test_dataset  = SentimentSarcasmDataset(test_encodings, test_labels, test_sarc)

# ----------------------
# 6. Load DistilBERT sentiment model
# ----------------------
sent_model = DistilBertForSequenceClassification.from_pretrained("distilbert-base-uncased", num_labels=3)
sent_model.to(device)

# ----------------------
# 7. DataLoader and optimizer
# ----------------------
train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
test_loader  = DataLoader(test_dataset, batch_size=16)
optimizer = AdamW(sent_model.parameters(), lr=5e-5)

# ----------------------
# 8. Training Loop
# ----------------------
epochs = 3  # Increase for better results
sent_model.train()
for epoch in range(epochs):
    print(f"\nEpoch {epoch+1}/{epochs}")
    loop = tqdm(train_loader, leave=False)
    for batch in loop:
        # Move batch to device
        batch = {k:v.to(device) for k,v in batch.items() if k != 'sarcasm'}
        outputs = sent_model(**batch)
        loss = outputs.loss

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        loop.set_description(f"Loss: {loss.item():.4f}")

# ----------------------
# 9. Evaluation
# ----------------------
sent_model.eval()
preds, true_labels = [], []

with torch.no_grad():
    for batch in tqdm(test_loader, leave=False):
        batch_cpu = {k:v.to(device) for k,v in batch.items() if k != 'sarcasm'}
        outputs = sent_model(**batch_cpu)
        logits = outputs.logits
        predictions = torch.argmax(logits, dim=-1)
        preds.extend(predictions.cpu().numpy())
        true_labels.extend(batch['labels'].cpu().numpy())

print("\nAccuracy:", accuracy_score(true_labels, preds))
print("\nClassification Report:\n", classification_report(true_labels, preds, target_names=['negative','neutral','positive']))
print("\nConfusion Matrix:\n", confusion_matrix(true_labels, preds))

# ----------------------
# 10. Save model and tokenizer
# ----------------------
sent_model.save_pretrained("sarcasm_aware_sentiment_model")
sent_tokenizer.save_pretrained("sarcasm_aware_sentiment_tokenizer")
print("\n✅ Sarcasm-aware sentiment model saved!")
