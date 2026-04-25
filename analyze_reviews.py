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


def competitive_analysis(df: pd.DataFrame):
    """Analyze reviews mentioning Zomato — what features are being compared."""
    print_section("COMPETITIVE ANALYSIS (Zomato Mentions)")
    zomato_mask = df["content_lower"].str.contains("zomato", regex=False)
    zomato_reviews = df[zomato_mask]

    print(f"  Reviews mentioning Zomato: {len(zomato_reviews):,}")
    print(f"  Avg rating of these reviews: {zomato_reviews['score'].mean():.2f}")
    print(f"  % that are 1-2 star: {(zomato_reviews['score'] <= 2).mean()*100:.1f}%")

    # Categorize what's being compared
    comparison_themes = {
        "Better app/UI": ["better app", "zomato app is better", "zomato is better", "zomato better"],
        "Better support": ["zomato support", "zomato customer", "zomato help"],
        "Better payouts": ["zomato pay", "zomato commission", "zomato earning"],
        "Switching/leaving": ["switch to zomato", "shifting to zomato", "move to zomato",
                              "going to zomato", "prefer zomato", "join zomato", "left swiggy"],
        "Better visibility": ["zomato order", "zomato gives more", "more orders on zomato"],
        "Better partner treatment": ["zomato treats", "zomato respect", "zomato values"],
    }

    print(f"\n  {'Comparison Category':<30} {'Count':>6}")
    print(f"  {'-'*30} {'-'*6}")
    for category, keywords in comparison_themes.items():
        pattern = "|".join(re.escape(kw) for kw in keywords)
        count = zomato_reviews["content_lower"].str.contains(pattern, regex=True).sum()
        print(f"  {category:<30} {count:>6,}")

    # Sample Zomato comparison reviews
    print(f"\n  Top upvoted Zomato comparison reviews:")
    top_zomato = zomato_reviews.nlargest(5, "thumbsUpCount")
    for i, (_, row) in enumerate(top_zomato.iterrows(), 1):
        content = str(row["content"])[:180]
        print(f"    [{i}] ({row['score']}/5, {row['thumbsUpCount']} upvotes) {content}")


def financial_impact_analysis(df: pd.DataFrame):
    """Extract and quantify financial complaints — amounts, deductions, ad spend."""
    print_section("FINANCIAL IMPACT ANALYSIS")
    neg = df[df["score"] <= 2]

    # Extract currency amounts
    amount_pattern = r'(?:rs\.?|₹|inr)\s*(\d[\d,]*)'
    amounts = []
    for text in neg["content_lower"]:
        found = re.findall(amount_pattern, text)
        for a in found:
            try:
                val = int(a.replace(",", ""))
                if 10 <= val <= 1000000:  # Filter noise
                    amounts.append(val)
            except ValueError:
                pass

    print(f"  Reviews with financial amounts (1-2 star): {len(amounts)}")
    if amounts:
        print(f"  Amounts mentioned range: ₹{min(amounts):,} — ₹{max(amounts):,}")
        print(f"  Median amount mentioned: ₹{sorted(amounts)[len(amounts)//2]:,}")
        print(f"  Most common amounts:")
        for val, cnt in Counter(amounts).most_common(10):
            print(f"    ₹{val:>8,}  mentioned {cnt} times")

    # Financial sub-themes
    fin_themes = {
        "Ad spend / ROI complaints": ["ads", "advertising", "promotion", "boost", "visibility", "ad pack", "growth pack"],
        "Hidden deductions": ["deduction", "deducted", "hidden charge", "extra charge", "cut money"],
        "Commission disputes": ["commission", "27%", "25%", "30%", "percentage"],
        "Cancellation penalties": ["penalty", "fine", "cancellation charge", "cancel.*charge"],
        "Delayed settlements": ["settlement", "payout delay", "payment delay", "not received"],
        "Refund from partner payout": ["refund.*payout", "refund.*deduct", "customer refund"],
    }

    print(f"\n  {'Financial Sub-theme':<35} {'Count':>6} {'Avg Rating':>10}")
    print(f"  {'-'*35} {'-'*6} {'-'*10}")
    for theme, keywords in fin_themes.items():
        pattern = "|".join(kw for kw in keywords)
        mask = df["content_lower"].str.contains(pattern, regex=True)
        matched = df[mask]
        if len(matched) > 0:
            print(f"  {theme:<35} {len(matched):>6,} {matched['score'].mean():>10.2f}")


def sub_theme_analysis(df: pd.DataFrame):
    """Break major themes into more granular sub-clusters."""
    print_section("SUB-THEME ANALYSIS (Granular Pain Points)")

    sub_themes = {
        "ORDER / DELIVERY — Sub-clusters": {
            "Auto-online / forced online": ["automatically on", "auto on", "automatically turn",
                                             "goes on automatically", "switch on itself", "auto open"],
            "Cancellation penalties": ["cancellation fine", "cancellation charge", "cancel penalty",
                                       "cancellation fee", "cancelled.*charge"],
            "Order details not visible": ["can't see order", "order detail", "no order info",
                                           "order not showing", "not visible"],
            "Late / delayed orders": ["late delivery", "delayed", "too long", "waiting"],
            "Wrong / missing items": ["wrong order", "missing item", "wrong item", "not delivered"],
        },
        "APP — Sub-clusters": {
            "Crashes on open": ["crash", "closes automatically", "app close", "force close"],
            "Slow / laggy": ["slow", "lag", "takes long", "loading forever", "infinite time"],
            "Login / session issues": ["session expired", "log in again", "keeps logging out"],
            "Features removed in update": ["removed.*feature", "update.*removed", "business section.*removed",
                                            "removed.*business", "new update.*removed"],
            "Notification failures": ["notification.*not", "not.*notification", "no notification",
                                       "ring", "alert"],
        },
        "PAYOUT — Sub-clusters": {
            "Commission too high": ["commission", "27%", "25%", "30%", "percentage.*high"],
            "Hidden deductions": ["deduction", "deducted", "hidden charge", "without informing"],
            "Ad spend with poor ROI": ["ads.*cost", "ad.*worth", "promotion.*cost", "growth pack",
                                        "spend.*ad", "ad.*spend"],
            "Delayed payouts": ["payout.*delay", "settlement.*delay", "payment.*pending",
                                 "not received.*payment"],
        },
    }

    for group_name, sub_dict in sub_themes.items():
        print(f"\n  {group_name}")
        print(f"  {'Sub-theme':<35} {'Total':>6} {'1-2★':>6} {'Avg':>5}")
        print(f"  {'-'*35} {'-'*6} {'-'*6} {'-'*5}")
        for sub_name, keywords in sub_dict.items():
            pattern = "|".join(kw for kw in keywords)
            mask = df["content_lower"].str.contains(pattern, regex=True)
            matched = df[mask]
            neg = (matched["score"] <= 2).sum()
            avg = matched["score"].mean() if len(matched) > 0 else 0
            print(f"  {sub_name:<35} {len(matched):>6,} {neg:>6,} {avg:>5.2f}")


def churn_signals(df: pd.DataFrame):
    """Detect language indicating partner attrition."""
    print_section("CHURN SIGNAL DETECTION")

    churn_phrases = {
        "Switching to Zomato": ["switch to zomato", "shifting to zomato", "move to zomato",
                                 "going to zomato", "prefer zomato", "join zomato", "moved to zomato"],
        "Leaving / closing": ["leaving swiggy", "left swiggy", "closing.*restaurant",
                               "removing.*swiggy", "quit swiggy", "leave swiggy", "stop using"],
        "Never again / worst ever": ["never again", "worst ever", "worst app ever",
                                      "never use", "waste of time", "total waste", "pathetic"],
        "Threatening / warning others": ["don't join", "don't register", "stay away",
                                          "beware", "fraud", "cheating", "scam", "loot"],
        "Comparing unfavorably": ["zomato is better", "better than swiggy", "worst than",
                                   "compared to zomato", "unlike zomato"],
    }

    total_churn = 0
    print(f"\n  {'Churn Signal':<35} {'Count':>6} {'Avg Rating':>10} {'Upvotes':>10}")
    print(f"  {'-'*35} {'-'*6} {'-'*10} {'-'*10}")
    for signal, phrases in churn_phrases.items():
        pattern = "|".join(re.escape(p) for p in phrases)
        mask = df["content_lower"].str.contains(pattern, regex=True)
        matched = df[mask]
        upvotes = matched["thumbsUpCount"].sum()
        total_churn += len(matched)
        if len(matched) > 0:
            print(f"  {signal:<35} {len(matched):>6,} {matched['score'].mean():>10.2f} {upvotes:>10,}")

    print(f"\n  Total reviews with churn signals: {total_churn:,}")
    print(f"  As % of all reviews: {total_churn/len(df)*100:.1f}%")


def upvote_weighted_themes(df: pd.DataFrame):
    """Re-rank themes by total upvotes (shared resonance) vs raw count."""
    print_section("UPVOTE-WEIGHTED THEME ANALYSIS")
    print("  (Themes ranked by total upvotes — measures shared pain, not just individual complaints)")

    results = []
    for theme, keywords in THEMES.items():
        pattern = "|".join(re.escape(kw) for kw in keywords)
        mask = df["content_lower"].str.contains(pattern, regex=True)
        matched = df[mask]
        neg_matched = matched[matched["score"] <= 2]
        total_upvotes = neg_matched["thumbsUpCount"].sum()
        avg_upvotes = neg_matched["thumbsUpCount"].mean() if len(neg_matched) > 0 else 0
        results.append((theme, len(neg_matched), total_upvotes, avg_upvotes))

    results.sort(key=lambda x: x[2], reverse=True)

    print(f"\n  {'Theme':<30} {'Neg Reviews':>11} {'Total Upvotes':>13} {'Avg Upvotes':>11}")
    print(f"  {'-'*30} {'-'*11} {'-'*13} {'-'*11}")
    for theme, count, total_up, avg_up in results:
        print(f"  {theme:<30} {count:>11,} {total_up:>13,} {avg_up:>11.1f}")


def temporal_analysis(df: pd.DataFrame):
    """Analyze rating trends by app version and temporal patterns."""
    print_section("TEMPORAL & VERSION ANALYSIS")

    # Year-over-year trend
    df_copy = df.copy()
    df_copy["year"] = df_copy["at"].dt.year
    yearly = df_copy.groupby("year").agg(
        avg_rating=("score", "mean"),
        count=("score", "count"),
        pct_negative=("score", lambda x: (x <= 2).mean() * 100),
    )

    print("  Year-over-Year Trend:")
    print(f"  {'Year':<6} {'Avg Rating':>10} {'Reviews':>8} {'% Negative':>10}")
    print(f"  {'-'*6} {'-'*10} {'-'*8} {'-'*10}")
    for year, row in yearly.iterrows():
        print(f"  {year:<6} {row['avg_rating']:>10.2f} {int(row['count']):>8,} {row['pct_negative']:>9.1f}%")

    # Worst versions (with 10+ reviews)
    print("\n  Worst App Versions (avg rating < 2.0, 10+ reviews):")
    ver = (
        df[df["appVersion"].notna()]
        .groupby("appVersion")
        .agg(avg_rating=("score", "mean"), count=("score", "count"))
    )
    worst = ver[(ver["count"] >= 10) & (ver["avg_rating"] < 2.0)].sort_values("avg_rating")
    print(f"  {'Version':<12} {'Avg Rating':>10} {'Reviews':>8}")
    print(f"  {'-'*12} {'-'*10} {'-'*8}")
    for version, row in worst.head(10).iterrows():
        print(f"  {version:<12} {row['avg_rating']:>10.2f} {int(row['count']):>8,}")


def main():
    df = load_data(CSV_FILE)

    overview(df)
    monthly_trends(df)
    version_analysis(df)
    theme_analysis(df)
    word_frequency(df)
    top_negative_reviews(df)
    sample_reviews_per_theme(df)

    # Deep analysis
    competitive_analysis(df)
    financial_impact_analysis(df)
    sub_theme_analysis(df)
    churn_signals(df)
    upvote_weighted_themes(df)
    temporal_analysis(df)

    print(f"\n{'='*70}")
    print("  ANALYSIS COMPLETE")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
