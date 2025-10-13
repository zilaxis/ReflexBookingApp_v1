from collections import Counter
import math
import re
from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI(title="Wordsmith Studio")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def analyse_text(text: str) -> dict:
    stripped_text = text.strip()

    words = [w for w in re.split(r"\s+", stripped_text) if w] if stripped_text else []
    word_count = len(words)

    characters_with_spaces = len(text)
    characters_without_spaces = len(re.sub(r"\s+", "", text))

    sentences = [s for s in re.split(r"[.!?…]+", stripped_text) if s.strip()]
    sentence_count = len(sentences)

    paragraphs = [p for p in re.split(r"\n\s*\n", stripped_text) if p.strip()]
    paragraph_count = len(paragraphs)

    line_count = len(text.splitlines()) if text else 0

    reading_time_minutes = word_count / 200 if word_count else 0
    reading_time = {
        "minutes": int(reading_time_minutes),
        "seconds": int(math.ceil((reading_time_minutes % 1) * 60)),
    }

    cleaned_words = [re.sub(r"[^\w'-]", "", w.lower()) for w in words]
    cleaned_words = [w for w in cleaned_words if w]
    top_words = Counter(cleaned_words).most_common(5)

    average_word_length = (
        round(sum(len(word) for word in cleaned_words) / len(cleaned_words), 2)
        if cleaned_words
        else 0
    )

    return {
        "word_count": word_count,
        "characters_with_spaces": characters_with_spaces,
        "characters_without_spaces": characters_without_spaces,
        "sentence_count": sentence_count,
        "paragraph_count": paragraph_count,
        "line_count": line_count,
        "reading_time": reading_time,
        "top_words": top_words,
        "average_word_length": average_word_length,
    }


@app.get("/", response_class=HTMLResponse)
async def show_counter(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "word_counter.html",
        {"request": request, "text": "", "result": None},
    )


@app.post("/count", response_class=HTMLResponse)
async def count_words(request: Request) -> HTMLResponse:
    body = await request.body()
    parsed_body = parse_qs(body.decode("utf-8")) if body else {}
    text = parsed_body.get("text", [""])[0]
    analysis = analyse_text(text)

    return templates.TemplateResponse(
        "word_counter.html",
        {
            "request": request,
            "text": text,
            "result": analysis,
        },
    )
