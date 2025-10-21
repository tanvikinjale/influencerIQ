# ----------------------
# Import Libraries
# ----------------------
import torch
import torch.nn.functional as F
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import matplotlib.pyplot as plt
from tqdm import tqdm
from collections import defaultdict
import pandas as pd

# ----------------------
# 1️⃣ Device setup
# ----------------------
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"✅ Using device: {device}")

# ----------------------
# 2️⃣ Load Sentiment Model
# ----------------------
sent_model = DistilBertForSequenceClassification.from_pretrained("sarcasm_aware_sentiment_model")
sent_tokenizer = DistilBertTokenizerFast.from_pretrained("sarcasm_aware_sentiment_tokenizer")
sent_model.to(device)
sent_model.eval()

label_map = {0: "negative", 1: "neutral", 2: "positive"}

def predict_sentiment_probs(text):
    inputs = sent_tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128).to(device)
    with torch.no_grad():
        outputs = sent_model(**inputs)
        logits = outputs.logits
        probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
    prob_dict = {label_map[i]: float(probs[i] * 100) for i in range(len(probs))}
    predicted_label = max(prob_dict, key=prob_dict.get)
    return predicted_label, prob_dict

# ----------------------
# 3️⃣ Load Sarcasm Detection Model (working model)
# ----------------------
sarcasm_tokenizer = AutoTokenizer.from_pretrained("helinivan/english-sarcasm-detector")
sarcasm_model = AutoModelForSequenceClassification.from_pretrained("helinivan/english-sarcasm-detector").to(device)
sarcasm_model.eval()

def detect_sarcasm(text):
    inputs = sarcasm_tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128).to(device)
    with torch.no_grad():
        logits = sarcasm_model(**inputs).logits
        probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
    sarcasm_prob = probs[1] * 100  # label 1 = sarcastic
    label = "sarcastic" if sarcasm_prob > 50 else "not sarcastic"
    return label, sarcasm_prob

# ----------------------
# 4️⃣ Test Comments
# ----------------------
comments = [
    "Oh wonderful, the app crashed again — just what I needed today.",
    "Love how the 'update' made everything slower. Great job, developers!",
    "Wow, another pop-up ad — exactly what I was hoping for.",
    "I love how fast and easy this app is to use.",
    "My order arrived earlier than expected, very happy!",
    "I hate how slow the app is sometimes.",
    "Perfect! My Wi-Fi disconnected right when I hit submit.",
    "Great, my phone froze again. Totally a feature, not a bug.",
    "Amazing, another 'team-building' activity on my day off.",
    "Oh, it broke after one use — must be premium quality!",
    "Everything about this service is just perfect.",
    "I can’t imagine going back to the old way of doing this.",
    "Yay, another meeting that could’ve been an email.",
    "Oh great, traffic again — what a surprise!",
    "Love waking up early on weekends, so relaxing.",
    "I’m happy with the purchase, but the shipping was slow.",
    "This product is amazing, but a bit expensive.",
    "I’m frustrated with constant bugs in the app.",
    "Wow, spilled coffee on my white shirt — just the look I wanted.",
    "Sure, because nothing says 'fun' like doing laundry all night."
]

# ----------------------
# 5️⃣ Run both models
# ----------------------
results = []
overall_probs = defaultdict(float)

print("\n==============================")
print("📊 Sentiment + Sarcasm Predictions")
print("==============================\n")

for i, comment in enumerate(tqdm(comments, desc="Analyzing comments")):
    sent_label, sent_probs = predict_sentiment_probs(comment)
    sarcasm_label, sarcasm_prob = detect_sarcasm(comment)

    print(f"{i+1:02d}. {comment}")
    print(f"   → Sentiment: {sent_label.upper()} | {sent_probs}")
    print(f"   → Sarcasm: {sarcasm_label.upper()} ({sarcasm_prob:.2f}%)\n")

    results.append({
        "Comment": comment,
        "Predicted Sentiment": sent_label,
        **sent_probs,
        "Sarcasm Label": sarcasm_label,
        "Sarcasm Probability (%)": round(sarcasm_prob, 2)
    })

    for k, v in sent_probs.items():
        overall_probs[k] += v

# ----------------------
# 6️⃣ Average Sentiment
# ----------------------
num_comments = len(comments)
avg_probs = {k: round(v / num_comments, 2) for k, v in overall_probs.items()}

print("\n==============================")
print("✅ Average Sentiment Probabilities (All Comments)")
print("==============================")
print(avg_probs)

# ----------------------
# 7️⃣ Plot Results
# ----------------------
labels = list(avg_probs.keys())
values = list(avg_probs.values())

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.pie(values, labels=labels, autopct='%1.1f%%',
        colors=['#ff6666', '#ffcc66', '#66b3ff'])
plt.title("Average Sentiment Distribution (Pie Chart)")

plt.subplot(1, 2, 2)
plt.bar(labels, values, color=['#ff6666', '#ffcc66', '#66b3ff'])
plt.ylabel("Average Probability (%)")
plt.title("Average Sentiment Distribution (Bar Chart)")

plt.tight_layout()
plt.show()

# ----------------------
# 8️⃣ Save Results to CSV
# ----------------------
df = pd.DataFrame(results)
df.to_csv("sentiment_sarcasm_results.csv", index=False)
print("\n💾 Saved detailed results to 'sentiment_sarcasm_results.csv'")
