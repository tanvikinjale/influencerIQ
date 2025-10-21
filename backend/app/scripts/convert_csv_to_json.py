import pandas as pd
import json
import math
import os

# Function to convert k/m/b to actual numbers
def convert_value(value):
    if isinstance(value, str):
        value = value.lower().strip()
        if "k" in value:
            return float(value.replace("k", "")) * 1_000
        elif "m" in value:
            return float(value.replace("m", "")) * 1_000_000
        elif "b" in value:
            return float(value.replace("b", "")) * 1_000_000_000
    try:
        return float(value)
    except:
        return 0

# Handle missing values
def handle_missing_values(row):
    for key, value in row.items():
        if pd.isna(value):
            row[key] = "Unknown" if isinstance(value, str) else 0
    return row

# Score calculation logic
def calculate_scores(influencer):
    try:
        influence_score = float(influencer.get("influence_score", 0))
        engagement_rate = float(influencer.get("avg_engagement", "0%").replace("%", "")) / 100
        posts = convert_value(influencer.get("posts", "0k"))
        avg_likes = convert_value(influencer.get("avg_likes", "0m"))
        followers = convert_value(influencer.get("followers", "0m"))
        reputation_score = 50

        credibility_score = (0.4 * influence_score) + (0.3 * engagement_rate * 100) + (0.3 * reputation_score)
        longevity_score = math.log(posts + 1)
        engagement_quality_score = (avg_likes / followers) * 100 if followers else 0
        influenceiq_score = credibility_score + longevity_score + engagement_quality_score

        return {
            "credibility_score": credibility_score,
            "longevity_score": longevity_score,
            "engagement_quality_score": engagement_quality_score,
            "influenceiq_score": influenceiq_score,
        }
    except Exception as e:
        print(f"Error calculating scores: {e}")
        return {
            "credibility_score": 0,
            "longevity_score": 0,
            "engagement_quality_score": 0,
            "influenceiq_score": 0,
        }

def main():
    # You can modify the paths below if needed
    csv_file_path = 'data/top_insta_influencers_data_with_index.csv'
    json_file_path = 'data/output_file.json'

    if not os.path.exists(csv_file_path):
        print(f"CSV file not found at: {csv_file_path}")
        return

    df = pd.read_csv(csv_file_path)
    json_data = []

    for _, row in df.iterrows():
        influencer = row.to_dict()
        influencer = handle_missing_values(influencer)
        scores = calculate_scores(influencer)
        influencer.update(scores)
        json_data.append(influencer)

    with open(json_file_path, 'w') as json_file:
        json.dump(json_data, json_file, indent=4)

    print(f"✅ Converted '{csv_file_path}' to '{json_file_path}' successfully.")

if __name__ == "__main__":
    main()
