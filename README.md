# Text-to-SQL AI

A local web application that turns plain-English questions into SQLite queries and displays the results.

Built with Python, FastAPI, SQLite, and Qwen2.5-Coder running locally through Ollama. The interface uses HTML, CSS, and JavaScript.

## Features

- Ask questions about customers, products, and purchases.
- Generate SQL using a local AI model.
- View database results in a table.
- Inspect the generated SQL.
- Handle empty questions and common AI connection errors.
- Run four automated checks against the sample data.

## Example questions

- Which customers live in Austin?
- How many customers live in Denver?
- What products did Aisha buy, and how many of each?
- How much has each customer spent in dollars?

## Requirements

- Python and pip
- Ollama
- Internet access for the initial package and model downloads

The application uses a local model and does not require a paid AI API key. Performance depends on the computer’s available memory and processing power.

## Setup on Windows

Open PowerShell in the project folder.

Create the Python environment:

```powershell
python -m venv .venv
```

Install the recorded dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create the sample database:

```powershell
.\.venv\Scripts\python.exe database\create_database.py
```

This creates `database/store.db` with three customers, three products, and four purchases. Running the setup again does not duplicate the sample rows.

Install Ollama from https://ollama.com/download/windows.

In another PowerShell window, download and start the model:

```powershell
ollama run qwen2.5-coder:3b
```

Keep Ollama running.

## Run the application

From the project folder:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open the webpage:

http://127.0.0.1:8000/

Interactive API documentation:

http://127.0.0.1:8000/docs

## Run the tests

Keep the application and Ollama running. In another PowerShell window, run:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The four tests check filtering, counting, purchases, and spending against the original sample data. They call the real local model and compare returned values rather than exact SQL text.

## How it works

1. The webpage sends a question to `POST /ask`.
2. FastAPI sends the question and database schema to Ollama.
3. The model generates a SQLite query.
4. The application opens the database in read-only mode and executes the query.
5. The webpage displays the results and generated SQL.

## Project structure

```text
app/
    __init__.py
    main.py
    index.html
database/
    create_database.py
tests/
    test_api.py
requirements.txt
.gitignore
README.md
```

The virtual environment and generated database are excluded from Git.

## Current limitations

- This is a learning prototype intended for local use.
- AI-generated SQL can be incorrect, even when it runs successfully.
- Only queries beginning with `SELECT` are accepted; this check is not a complete SQL validator.
- Results are limited to 100 rows.
- The schema supplied to the model is defined in the application code.
- Passing the sample tests does not guarantee correct answers to every question.