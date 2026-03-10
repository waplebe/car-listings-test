import os
import logging
from dataclasses import dataclass
from typing import Optional

from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
import httpx


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    pass


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[str]
    make: Mapped[str]
    model: Mapped[str]
    year: Mapped[int]
    price: Mapped[float]
    color: Mapped[Optional[str]]
    url: Mapped[str]


DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@db:5432/cars")
engine = create_engine(DATABASE_URL, future=True)


@dataclass
class SearchFilters:
    make: Optional[str] = None
    color: Optional[str] = None
    max_price: Optional[float] = None


async def extract_filters_with_llm(query: str) -> SearchFilters:
    """
    Пример использования Function Calling через произвольный LLM API.
    Ожидается, что LLM вернёт JSON вида:
    {"make": "...", "color": "...", "max_price": 2000000}
    """
    api_key = os.getenv("LLM_API_KEY")
    api_base = os.getenv("LLM_API_BASE", "https://api.openai.com/v1")
    if not api_key:
        # Фоллбек: простой, очень грубый парсер на случай отсутствия ключа.
        lower = query.lower()
        make = None
        color = None
        max_price = None
        for m in ["bmw", "mercedes", "audi", "toyota", "honda"]:
            if m in lower:
                make = m.upper()
                break
        for c in ["красн", "бел", "черн", "син", "сер"]:
            if c in lower:
                color = c
                break
        # очень грубо достаём число
        import re

        nums = re.findall(r"\d{3,}", lower)
        if nums:
            max_price = float(nums[0]) * (1_000 if len(nums[0]) <= 3 else 1)
        return SearchFilters(make=make, color=color, max_price=max_price)

    # Пример вызова LLM API c function calling (упрощённо, без конкретной привязки к провайдеру)
    prompt = (
        "Извлеки фильтры поиска авто из запроса пользователя. "
        "Верни JSON с полями make (марка, латиницей), color (цвет на русском или None), "
        "max_price (целое число в рублях или None). Запрос: " + query
    )

    async with httpx.AsyncClient(base_url=api_base, timeout=20.0) as client:
        resp = await client.post(
            "/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "Ты помогаешь парсить запросы о поиске авто."},
                    {"role": "user", "content": prompt},
                ],
                "response_format": {"type": "json_object"},
            },
        )
        resp.raise_for_status()
        data = resp.json()
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:  # noqa: PERF203
            logger.error("Unexpected LLM response: %s", exc)
            return SearchFilters()

    import json

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        return SearchFilters()

    return SearchFilters(
        make=parsed.get("make"),
        color=parsed.get("color"),
        max_price=parsed.get("max_price"),
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:  # noqa: ARG001
    await update.message.reply_text(
        "Привет! Отправь запрос в свободной форме, например:\n"
        "«Найди красную BMW до 2 млн»."
    )


async def handle_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:  # noqa: ARG001
    if not update.message or not update.message.text:
        return

    text = update.message.text
    await update.message.reply_text("Секунду, подбираю варианты...")

    filters_ = await extract_filters_with_llm(text)

    with Session(engine) as session:
        stmt = select(Car)
        if filters_.make:
            stmt = stmt.where(Car.make.ilike(f"%{filters_.make}%"))
        if filters_.color:
            stmt = stmt.where(Car.color.ilike(f"%{filters_.color}%"))
        if filters_.max_price is not None:
            stmt = stmt.where(Car.price <= filters_.max_price)

        cars = session.scalars(stmt.limit(10)).all()

    if not cars:
        await update.message.reply_text("Ничего не нашёл по такому запросу.")
        return

    lines = []
    for car in cars:
        line = f"{car.make} {car.model}, {car.year} г., {int(car.price):,} ₽".replace(",", " ")
        if car.color:
            line += f", {car.color}"
        line += f"\n{car.url}"
        lines.append(line)

    await update.message.reply_text("\n\n".join(lines))


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_query))

    app.run_polling()


if __name__ == "__main__":
    main()

