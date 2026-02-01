import os
from dotenv import load_dotenv
load_dotenv()  # Tämä lukee .env-tiedoston ympäristömuuttujiin

from openai import OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


from tenacity import retry, wait_exponential, stop_after_attempt
from openai import OpenAI
import os, re, json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

SYSTEM_PROMPT = """You are a telecom supply-chain crisis analyst.
Input: multiple short news/alert snippets.
Return ONLY valid JSON with keys:
- summary: 2-4 sentence summary on 5G supply chain impact
- risk_score: 0-100
- risk_level: LOW/MEDIUM/HIGH
- reasons: list of 3-5 short bullet reasons.
"""

def clean_text(s: str) -> str:
    """Poistaa kaikki ongelmalliset merkit ja palauttaa UTF-8 kelpoisen tekstin."""
    if not s:
        return ""
    try:
        s = s.encode("utf-8", "ignore").decode("utf-8", "ignore")
    except:
        s = re.sub(r"[^\x00-\x7F]+"," ", s)  # poista ei-ASCII varmuuden vuoksi
    # Rajataan pituutta
    return s.strip()[:800]

def force_json(obj):
    """Varmistaa että saadaan järkevä JSON."""
    try:
        score = int(obj.get("risk_score", 30))
    except:
        score = 30
    if score < 40:
        level = "LOW"
    elif score < 70:
        level = "MEDIUM"
    else:
        level = "HIGH"
    summary = obj.get("summary","").strip() or "No summary available."
    reasons = obj.get("reasons", [])
    if not isinstance(reasons, list):
        reasons = [str(reasons)]
    return {
        "summary": summary,
        "risk_score": score,
        "risk_level": level,
        "reasons": [str(r).strip("-• ") for r in reasons]
    }

def extract_json(text: str):
    """Etsii JSONin mallin vastauksesta."""
    try:
        return json.loads(text)
    except:
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except:
                return None
    return None

def sanitize_input(texts):
    safe = []
    for t in texts:
        try:
            # Muunna teksti UTF-8:ksi ja poista mahdottomat merkit
            t = t.encode("utf-8", "ignore").decode("utf-8")
        except:
            # Jos ei onnistu, poista kaikki erikoismerkit
            t = str(t).encode("ascii", "ignore").decode("ascii")
        safe.append(t)
    return safe

    texts = sanitize_input(texts)

@retry(wait=wait_exponential(min=1, max=20), stop=stop_after_attempt(3))
def analyze_texts(texts):
    """Analysoi uutiset LLM:llä ja palauttaa riskipisteet JSONina."""
    if not texts:
        return {"summary":"No input.","risk_score":10,"risk_level":"LOW","reasons":[]}

    # Siivotaan kaikki tekstit
    cleaned = [clean_text(t) for t in texts if t.strip()]
    cleaned = cleaned[:20]  # rajoitetaan määrää
    joined = "\n\n---\n\n".join(cleaned)[:7000]

    messages = [
        {"role":"system","content":SYSTEM_PROMPT},
        {"role":"user","content":joined}
    ]

    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0
    )

    content = resp.choices[0].message.content or ""
    content = clean_text(content)

    parsed = extract_json(content)
    if parsed is None:
        parsed = {"summary":content[:500],"risk_score":30,"risk_level":"LOW","reasons":["No JSON parsed"]}

    return force_json(parsed)
