import { GoogleGenerativeAI } from "@google/generative-ai";

// Configuration (weights are no longer used in the simplified version)


/**
 * @typedef {Object} VideoData
 * @property {string} id
 * @property {string} description
 * @property {number} likes
 * @property {number} dislikes
 * @property {string[]} comments
 * @property {string} uploadDate
 */

/**
 * @typedef {Object} FinalRatingResult
 * @property {number} baseRating
 * @property {number} sponsorshipPenalty
 * @property {number} toxicityPenalty
 * @property {number} finalRating
 */

export async function calculateFinalRating(
  videos,
  subscriberCount
) {
  try {
    // Aggregate data from all videos
    const totalLikes = videos.reduce((sum, video) => sum + video.likes, 0);
    const totalDislikes = videos.reduce(
      (sum, video) => sum + video.dislikes,
      0
    );
    const totalViews = totalLikes + totalDislikes;
    const allComments = videos.flatMap((video) => video.comments);

    console.log("Total Likes:", totalLikes);
    console.log("Total Dislikes:", totalDislikes);
    console.log("Total Views:", totalViews);
    console.log("Total Comments:", allComments.length);

    // Calculate base rating (on a preliminary scale)
    const baseRating = calculateBaseRating(
      totalLikes,
      totalDislikes,
      totalViews,
      subscriberCount
    );
    console.log("Base Rating:", baseRating);

    // Check sponsorship (binary: 1 if any video is sponsored, else 0)
    const sponsorshipScore = videos.some((video) =>
      checkSponsorship(video.description)
    )
      ? 1
      : 0;
    console.log("Sponsorship Score:", sponsorshipScore);

    // Analyze toxicity (percentage of toxic comments)
    const toxicityScore = await analyzeToxicity(allComments);
    console.log("Toxicity Score:", toxicityScore);

    // Simplified final rating: add base rating and sponsorship score, then subtract toxicity score
    const rawFinalRating = baseRating + sponsorshipScore - toxicityScore;
    console.log("Raw Final Rating (before scaling):", rawFinalRating);

    // Clamp the final rating to be between 1 and 5, then round to the nearest integer
    const clampedFinalRating = Math.max(1, Math.min(5, rawFinalRating));
    const finalFivePointRating = Math.round(clampedFinalRating);
    console.log("Final 5-Point Rating:", finalFivePointRating);

    return {
      baseRating: Number(baseRating.toFixed(2)),
      sponsorshipPenalty: sponsorshipScore, // 1 if sponsored, 0 otherwise
      toxicityPenalty: Number((toxicityScore * 10).toFixed(2)), // Just to show the penalty scale
      finalRating: finalFivePointRating,
    };
  } catch (error) {
    console.error("Final calculation error:", error);
    return {
      baseRating: 0,
      sponsorshipPenalty: 0,
      toxicityPenalty: 0,
      finalRating: 0,
    };
  }
}

// Helper function to calculate base rating (on a preliminary scale)
// This is a simplified version. It combines subscriber popularity, engagement, and like ratio.
function calculateBaseRating(
  likes,
  dislikes,
  views,
  subscribers
) {
  const maxSubs = 10_000_000; // Maximum subscribers for normalization
  const S = Math.log(subscribers + 1) / Math.log(maxSubs); // Subscriber score (0 to 1)
  const E = views > 0 ? (likes + dislikes) / views : 0; // Engagement score
  const L = likes / (likes + dislikes + 1); // Like ratio
  // We combine the metrics (adjust weights as needed) and scale to roughly a 1–5 range.
  const baseRating = (0.1 * S + 0.1 * E + 0.1 * L) * 5;
  return baseRating;
}

// Helper function to check for sponsorship keywords
function checkSponsorship(description) {
  const SPONSOR_KEYWORDS = [
    "sponsored by",
    "coupon code",
    "discount code",
    "use code",
    "affiliate link",
    "partnered with",
    "brought to you by",
    "promotion",
    "check out our sponsor",
    "exclusive deal",
    "unlimited access",
    "Use code",
    "10%",
    "20%",
    "15%",
    "This video is supported by",
    "15% off",
    "#ad",
    "sponsored",
    "partner",
    "#affiliate",
    "#brandambassador",
  ];
  return SPONSOR_KEYWORDS.some((k) =>
    new RegExp(`\\b${k}\\b`, "i").test(description)
  );
}

async function analyzeToxicity(comments) {
  if (comments.length === 0) return { negative: 0, neutral: 0, positive: 0 };

  try {
    const response = await fetch("http://localhost:8000/api/analyze-comments", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ comments: comments.slice(0, 50) })
    });

    if (!response.ok) {
      console.error("Backend sentiment API failed:", response.statusText);
      return { negative: 0, neutral: 0, positive: 0 };
    }

    const data = await response.json();
    return data.sentiment_counts;
  } catch (error) {
    console.error("Sentiment analysis error:", error);
    return { negative: 0, neutral: 0, positive: 0 };
  }
}

// Helper function to analyze toxicity of comments
// async function analyzeToxicity(comments) {
//   if (comments.length === 0) return 0;
//   const limitedComments = comments.slice(0, 10);
//   const genAI = new GoogleGenerativeAI(
//     "AIzaSyDtfj8qgt0O6FK0YszREV65ugbu2uW_w1w"
//   );
//   const model = genAI.getGenerativeModel({ model: "gemini-1.5-flash-latest" });
//   try {
//     const results = await Promise.all(
//       limitedComments.map(async (comment) => {
//         try {
//           const result = await model.generateContent(
//             `Analyze toxicity (respond only with "toxic" or "non-toxic"): "${comment}"`
//           );
//           return result.response.text().toLowerCase().includes("toxic") ? 1 : 0;
//         } catch (error) {
//           console.error(
//             "Comment analysis error:",
//             comment.substring(0, 20),
//             error
//           );
//           return 0;
//         }
//       })
//     );
//     // Compute toxicity percentage
//     return results.filter((val) => val === 1).length / limitedComments.length;
//   } catch (error) {
//     console.error("Toxicity analysis failed:", error);
//     return 0;
//   }
// }
