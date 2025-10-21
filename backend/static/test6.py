import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from torch.utils.data import DataLoader, Dataset
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification, AdamW

# ----------------------
# 1. Load cleaned dataset
# ----------------------
df = pd.read_csv("comments_cleaned_v2.csv")

# Encode sentiment labels
label_map = {"negative": 0, "neutral": 1, "positive": 2}
df["label"] = df["Sentiment"].map(label_map)

# ----------------------
# 2. Train/test split
# ----------------------
train_texts, test_texts, train_labels, test_labels = train_test_split(
    df["Cleaned_Comment"].tolist(),
    df["label"].tolist(),
    test_size=0.4,
    random_state=42,
    stratify=df["label"]
)

# ----------------------
# 3. Tokenization
# ----------------------
tokenizer = DistilBertTokenizerFast.from_pretrained('distilbert-base-uncased')

train_encodings = tokenizer(train_texts, truncation=True, padding=True, max_length=128)
test_encodings  = tokenizer(test_texts, truncation=True, padding=True, max_length=128)

# ----------------------
# 4. Create PyTorch Dataset
# ----------------------
class SentimentDataset(Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx])
        return item

train_dataset = SentimentDataset(train_encodings, train_labels)
test_dataset  = SentimentDataset(test_encodings, test_labels)

# ----------------------
# 5. Load model
# ----------------------
model = DistilBertForSequenceClassification.from_pretrained(
    'distilbert-base-uncased',
    num_labels=3
)

# Use GPU if available
device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
model.to(device)

# ----------------------
# 6. Training setup
# ----------------------
train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
optimizer = AdamW(model.parameters(), lr=5e-5)

# Training loop (1 epoch for demo, can increase)
model.train()
for epoch in range(1):
    print(f"Epoch {epoch+1}")
    for batch in train_loader:
        batch = {k:v.to(device) for k,v in batch.items()}
        outputs = model(**batch)
        loss = outputs.loss
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    print("Loss:", loss.item())

# ----------------------
# 7. Evaluation
# ----------------------
model.eval()
test_loader = DataLoader(test_dataset, batch_size=16)
preds, true_labels = [], []

with torch.no_grad():
    for batch in test_loader:
        batch = {k:v.to(device) for k,v in batch.items()}
        outputs = model(**batch)
        logits = outputs.logits
        predictions = torch.argmax(logits, dim=-1)
        preds.extend(predictions.cpu().numpy())
        true_labels.extend(batch['labels'].cpu().numpy())

# Metrics
print("\nAccuracy:", accuracy_score(true_labels, preds))
print("\nClassification Report:\n", classification_report(true_labels, preds, target_names=['negative','neutral','positive']))
print("\nConfusion Matrix:\n", confusion_matrix(true_labels, preds))

# ----------------------
# 8. Save model + tokenizer
# ----------------------
model.save_pretrained("sentiment_model_distilbert")
tokenizer.save_pretrained("sentiment_tokenizer")
print("\n✅ Model and tokenizer saved!")
