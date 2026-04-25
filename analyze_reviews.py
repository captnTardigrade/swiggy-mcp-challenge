import pandas as pd
import re
import sys
import io
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CSV_FILE = "reviews_1777101634008808600.csv"

THEMES = {
    "Login / OTP Issues": [
        "login", "otp", "log in", "sign in", "forgot password", "can't login",
        "unable to login", "phone lost", "verification", "authenticate",
    ],
    "Payout / Payment Problems": [
        "payout", "payment", "money", "deduction", "deducted", "salary",
        "commission", "charges", "settlement", "earning", "earnings",
        "paid", "refund", "scam",
    ],
    "App Crashes / Bugs": [
        "crash", "hang", "freeze", "bug", "slow", "lag", "not working",
        "not responding", "loading", "glitch", "error", "stuck",
        "update not working", "black screen", "white screen",
    ],
    "Customer Support": [
        "support", "customer care", "helpline", "call center", "no response",
        "not answering", "ticket", "complaint", "resolve", "resolved",
        "poc", "staff", "team",
    ],
    "Order / Delivery Issues": [
        "order", "delivery", "cancel", "cancelled", "delayed", "late",
        "wrong order", "missing", "not delivered",
    ],
    "UI / Usability": [
        "difficult", "confusing", "not easy", "ui", "interface", "design",
        "complicated", "user friendly", "menu", "navigate",
    ],
}


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["at"] = pd.to_datetime(df["at"])
    df["month"] = df["at"].dt.to_period("M")
    df["content_lower"] = df["content"].fillna("").str.lower()
    return df


def print_section(title: str):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")


def overview(df: pd.DataFrame):
    print_section("OVERVIEW")
    print(f"  Total reviews : {len(df):,}")
    print(f"  Date range    : {df['at'].min().date()} to {df['at'].max().date()}")
    print(f"  Average rating: {df['score'].mean():.2f} / 5")
    print()
    print("  Rating Distribution:")
    for score in range(5, 0, -1):
        count = (df["score"] == score).sum()
        pct = count / len(df) * 100
        bar = "#" * int(pct)
        print(f"    {score} star : {count:>5,}  ({pct:5.1f}%)  {bar}")


def monthly_trends(df: pd.DataFrame):
    print_section("MONTHLY TRENDS (last 12 months)")
    monthly = df.groupby("month").agg(
        avg_rating=("score", "mean"),
        count=("score", "count"),
    )
    recent = monthly.tail(12)
    print(f"  {'Month':<10} {'Avg Rating':>10} {'Reviews':>8}")
    print(f"  {'-'*10} {'-'*10} {'-'*8}")
    for period, row in recent.iterrows():
        print(f"  {str(period):<10} {row['avg_rating']:>10.2f} {int(row['count']):>8,}")


def version_analysis(df: pd.DataFrame):
    print_section("APP VERSION ANALYSIS (versions with 10+ reviews)")
    ver = (
        df[df["appVersion"].notna()]
        .groupby("appVersion")
        .agg(avg_rating=("score", "mean"), count=("score", "count"))
    )
    ver = ver[ver["count"] >= 10].sort_index()
    recent = ver.tail(15)
    print(f"  {'Version':<12} {'Avg Rating':>10} {'Reviews':>8}")
    print(f"  {'-'*12} {'-'*10} {'-'*8}")
    for version, row in recent.iterrows():
        flag = " <<" if row["avg_rating"] < 2.0 else ""
        print(
            f"  {version:<12} {row['avg_rating']:>10.2f} {int(row['count']):>8,}{flag}"
        )


def theme_analysis(df: pd.DataFrame):
    print_section("THEME / PAIN POINT ANALYSIS")

    theme_matches = {}
    for theme, keywords in THEMES.items():
        pattern = "|".join(re.escape(kw) for kw in keywords)
        mask = df["content_lower"].str.contains(pattern, regex=True)
        theme_matches[theme] = mask

    print(f"\n  {'Theme':<30} {'Total':>6} {'1-2 star':>8} {'4-5 star':>8} {'Avg':>5}")
    print(f"  {'-'*30} {'-'*6} {'-'*8} {'-'*8} {'-'*5}")

    theme_counts = []
    for theme, mask in theme_matches.items():
        matched = df[mask]
        total = len(matched)
        neg = ((matched["score"] <= 2)).sum()
        pos = ((matched["score"] >= 4)).sum()
        avg = matched["score"].mean() if total > 0 else 0
        theme_counts.append((theme, total, neg, pos, avg))

    theme_counts.sort(key=lambda x: x[1], reverse=True)
    for theme, total, neg, pos, avg in theme_counts:
        print(f"  {theme:<30} {total:>6,} {neg:>8,} {pos:>8,} {avg:>5.2f}")


def top_negative_reviews(df: pd.DataFrame, n: int = 15):
    print_section(f"TOP {n} MOST-UPVOTED NEGATIVE REVIEWS (1-2 stars)")
    neg = df[df["score"] <= 2].nlargest(n, "thumbsUpCount")
    for i, (_, row) in enumerate(neg.iterrows(), 1):
        content = str(row["content"])[:200]
        print(f"\n  [{i}] Rating: {row['score']}/5 | Upvotes: {row['thumbsUpCount']} | {row['at'].date()}")
        print(f"      {content}")


def sample_reviews_per_theme(df: pd.DataFrame, n: int = 3):
    print_section("SAMPLE REVIEWS PER THEME (1-2 star reviews)")
    for theme, keywords in THEMES.items():
        pattern = "|".join(re.escape(kw) for kw in keywords)
        mask = df["content_lower"].str.contains(pattern, regex=True) & (df["score"] <= 2)
        matched = df[mask]
        if matched.empty:
            continue
        # Pick reviews with most upvotes, or longest content for richness
        samples = matched.nlargest(n, "thumbsUpCount")
        print(f"\n  --- {theme} ---")
        for _, row in samples.iterrows():
            content = str(row["content"])[:200]
            print(f"    [{row['score']}/5] {content}")


def word_frequency(df: pd.DataFrame, n: int = 30):
    print_section(f"TOP {n} WORDS IN NEGATIVE REVIEWS (1-2 stars)")
    neg = df[df["score"] <= 2]
    stop_words = {
        "the", "is", "in", "it", "and", "to", "of", "a", "i", "my", "not",
        "this", "for", "are", "was", "but", "on", "with", "so", "very",
        "app", "swiggy", "have", "no", "they", "we", "an", "at", "from",
        "that", "all", "be", "has", "do", "or", "me", "its", "our", "their",
        "you", "us", "your", "just", "even", "also", "can", "will", "don't",
        "am", "been", "get", "got", "more", "than", "if", "only", "had",
        "what", "when", "how", "why", "after", "about", "any", "one", "by",
        "there", "them", "which", "too", "hi", "please", "hai", "ka", "ki",
        "ke", "ko", "se", "ye", "ho", "nahi", "kya", "hum", "he", "she",
        "as", "up", "out", "like", "time", "give", "use", "make", "still",
    }
    words = Counter()
    for text in neg["content_lower"]:
        tokens = re.findall(r"[a-z]+", text)
        words.update(t for t in tokens if t not in stop_words and len(t) > 2)

    print(f"  {'Word':<20} {'Count':>6}")
    print(f"  {'-'*20} {'-'*6}")
    for word, count in words.most_common(n):
        print(f"  {word:<20} {count:>6,}")


def main():
    df = load_data(CSV_FILE)

    overview(df)
    monthly_trends(df)
    version_analysis(df)
    theme_analysis(df)
    word_frequency(df)
    top_negative_reviews(df)
    sample_reviews_per_theme(df)

    print(f"\n{'='*70}")
    print("  ANALYSIS COMPLETE")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
