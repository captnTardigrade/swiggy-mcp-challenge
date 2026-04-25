from time import time_ns
import pandas as pd
from gplay_scraper import GPlayScraper
from typing import List, Dict

fields = [
    "reviewId",
    "userName",
    "score",
    "content",
    "thumbsUpCount",
    "appVersion",
    "at",
]

Review_Type = List[Dict[str, str]]


def get_reviews(app_id: str, count: int = 500) -> Review_Type:
    scraper = GPlayScraper()

    print("******* Getting Reviews *******")
    reviews = scraper.reviews_get_fields(
        app_id,
        fields,
        count=count,
    )

    return reviews


def export_reviews_to_csv(reviews: Review_Type) -> pd.DataFrame:
    df = pd.DataFrame.from_records(data=reviews)
    print(df.head())
    print("******* Exporting Reviews *******")
    df.to_csv(f"./reviews_{time_ns()}.csv", index=False)
    return df


def main():
    reviews = get_reviews("in.swiggy.partnerapp", count=42_000)
    export_reviews_to_csv(reviews)
    print("******* Done *******")


if __name__ == "__main__":
    main()
