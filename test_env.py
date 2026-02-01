import os
from dotenv import load_dotenv
load_dotenv()
print("OPENAI_API_KEY present:", bool(os.getenv("OPENAI_API_KEY")))
import sys
print("stdout enc:", getattr(sys.stdout, "encoding", None))
print("PYTHONUTF8:", os.getenv("PYTHONUTF8"))
