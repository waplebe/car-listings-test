import asyncio
import logging

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.base import SessionLocal
from app.models.car import Car


logger = logging.getLogger(__name__)
settings = get_settings()


async def fetch_listings() -> list[dict]:
    # NOTE: Simplified stub that demonstrates structure.
    # In a real implementation this would call the real carsensor.net API,
    # handle pagination and map fields properly.
    url = "https://www.carsensor.net/"
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            await client.get(url)
        except httpx.RequestError as exc:
            logger.warning("Network error when fetching cars: %s", exc)
            raise

    # Return a mocked list so the rest of the pipeline works.
    return [
        {
            "external_id": "demo-1",
            "make": "BMW",
            "model": "3 Series",
            "year": 2018,
            "price": 1900000,
            "color": "red",
            "url": "https://www.carsensor.net/demo-1",
        }
    ]


def upsert_listings(db: Session, listings: list[dict]) -> None:
    for item in listings:
        car = db.query(Car).filter(Car.external_id == item["external_id"]).first()
        if not car:
            car = Car(external_id=item["external_id"])
            db.add(car)

        car.make = item["make"]
        car.model = item["model"]
        car.year = item["year"]
        car.price = item["price"]
        car.color = item.get("color")
        car.url = item["url"]

    db.commit()


async def run_worker() -> None:
    while True:
        db: Session = SessionLocal()
        try:
            retries = 3
            for attempt in range(1, retries + 1):
                try:
                    listings = await fetch_listings()
                    upsert_listings(db, listings)
                    logger.info("Successfully upserted %d listings", len(listings))
                    break
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Attempt %d failed: %s", attempt, exc)
                    if attempt == retries:
                        logger.error("Giving up after %d attempts", retries)
                    else:
                        await asyncio.sleep(2 * attempt)
        finally:
            db.close()

        await asyncio.sleep(settings.SCRAPER_INTERVAL_SECONDS)


if __name__ == "__main__":
    asyncio.run(run_worker())

