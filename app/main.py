from fastapi.responses import FileResponse
from urllib.error import HTTPError, URLError
import json
from urllib.request import Request, urlopen
from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

DATABASE_PATH = Path(__file__).resolve().parent.parent / "database" / "store.db"


@app.get("/customers")
def get_customers(city: str = "Denver"):
    connection = sqlite3.connect(
        DATABASE_PATH.as_uri() + "?mode=ro",
        uri=True,
    )
    connection.row_factory = sqlite3.Row

    try:
        rows = connection.execute(
            "SELECT id, name, city FROM customers WHERE city = ? ORDER BY id",
            (city,),
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()

class QuestionRequest(BaseModel):
    question: str


@app.post("/ask")
def ask_question(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a question.",
        )

    payload = {
        "model": "qwen2.5-coder:3b",
        "system": (
            "Translate the user's question into one SQLite SELECT query. "
            "Use only these tables and columns:\n"
            "customers(id INTEGER, name TEXT, city TEXT)\n"
            "products(id INTEGER, name TEXT, price_cents INTEGER)\n"
            "orders(id INTEGER, customer_id INTEGER, product_id INTEGER, "
            "quantity INTEGER, order_date TEXT)\n"
            "Relationships:\n"
            "orders.customer_id = customers.id\n"
            "orders.product_id = products.id\n"
            "Each orders row represents one product purchase. "
            "Prices are stored in cents. To calculate a purchase total "
            "in dollars, use products.price_cents * orders.quantity / 100.0. "
            "For name comparisons, use COLLATE NOCASE to ignore letter case. "
            "When totaling quantities, use COALESCE(SUM(...), 0) so no matches returns zero. "
        ),
        "prompt": request.question,
        "stream": False,
    }

    ollama_request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(ollama_request, timeout=180) as response:
            result = json.load(response)

    except HTTPError as error:
        raise HTTPException(
            status_code=502,
            detail=(
                f"Ollama returned an error ({error.code}). "
                "Check that qwen2.5-coder:3b is installed."
            ),
        ) from error

    except TimeoutError as error:
        raise HTTPException(
            status_code=504,
            detail="The AI took too long to respond. Try again.",
        ) from error

    except URLError as error:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Open Ollama and try again.",
        ) from error

    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=502,
            detail="Ollama returned an unreadable response. Try again.",
        ) from error

    sql = result["response"].strip()

    # Remove Markdown code fences if the model includes them.
    if sql.startswith("```") and sql.endswith("```"):
        sql = "\n".join(sql.splitlines()[1:-1]).strip()

    # This first version supports queries that start with SELECT.
    if not sql.upper().startswith("SELECT"):
        raise HTTPException(
            status_code=400,
            detail="The model did not return a SELECT query. Try rephrasing.",
        )

    # Open the database for reading only.
    connection = sqlite3.connect(
        DATABASE_PATH.as_uri() + "?mode=ro",
        uri=True,
    )
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.execute(sql)
        rows = cursor.fetchmany(100)
        results = [dict(row) for row in rows]
    except sqlite3.Error:
        raise HTTPException(
            status_code=400,
            detail="The generated SQL could not run. Try rephrasing.",
        )
    finally:
        connection.close()

    return {
        "question": request.question,
        "generated_sql": sql,
        "results": results,
    }
@app.get("/")
def home():
    return FileResponse(
        Path(__file__).resolve().parent / "index.html",
        media_type="text/html",
    )