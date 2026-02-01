# Katastrofi-Agentti 5G

Katastrofi-Agentti 5G is a prototype application for monitoring disruptions in the 5G supply chain. It aggregates news and alerts, summarizes and scores risks using language models, and provides a simple web interface for analysis.

## Technologies Used

- Python 3
- Streamlit (web UI)
- Flask (optional, for API endpoints)
- Requests (HTTP requests)
- Feedparser (RSS/Atom feeds)
- Pydantic (data validation)
- python-dotenv (environment variables)
- OpenAI (LLM integration)
- tiktoken (token counting for LLM)
- Tenacity (retry logic)
- BeautifulSoup4 (HTML parsing)
- Humanize (date formatting)

## Features

- Fetches news and alerts related to 5G supply chain disruptions.
- Summarizes and scores risk using OpenAI language models.
- Provides fallback rule-based analysis if LLM is unavailable.
- Interactive filtering and analysis via Streamlit UI.

## Getting Started

1. **Clone the repository**

   ```
   git clone <your-repo-url>
   cd katastrofi-agentti-5g
   ```

2. **Install dependencies**

   ```
   pip install -r requirements.txt
   ```

3. **Set up environment variables**

   Create a `.env` file in the project root with at least the following:

   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

   Other environment variables can be added as needed.

4. **Run the application**

   ```
   streamlit run app.py
   ```

   The application will start in your browser.

## Notes

- The application requires an OpenAI API key for LLM-based analysis. If not provided, it will use a fallback rule-based method.
- News and alerts sources are defined in the agents modules.
- Data and analysis results are saved in the `data/` directory.

## Virtual Environment

To keep dependencies isolated, create and use a Python virtual environment for this project.

- Create a venv:

```
python -m venv venv
```

- Activate the venv (PowerShell):

```
.\venv\Scripts\Activate.ps1
```

- Activate the venv (Windows CMD):

```
.\venv\Scripts\activate
```

- Activate the venv (macOS / Linux):

```
source venv/bin/activate
```

- Install dependencies:

```
pip install -r requirements.txt
```

- Deactivate when done:

```
deactivate
```

This repository includes a `.gitignore` file that excludes `venv/` and other common temporary or build files.

## License

This project is for prototyping and demonstration purposes.