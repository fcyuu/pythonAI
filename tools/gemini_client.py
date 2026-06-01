import os
import time
from google import genai
from google.genai import errors as genai_errors
from dotenv import load_dotenv

load_dotenv()

MAX_RETRIES = 3

def generate(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY が設定されていません。.env ファイルを確認してください。")
    client = genai.Client(api_key=api_key)

    for attempt in range(MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return response.text
        except genai_errors.ClientError as e:
            if e.code == 429:
                # レート制限：リトライ遅延を取得して待機
                retry_delay = _extract_retry_delay(e) or (2 ** attempt * 10)
                if attempt < MAX_RETRIES - 1:
                    time.sleep(retry_delay)
                    continue
                raise RuntimeError(
                    f"APIのリクエスト制限に達しました。しばらく待ってから再試行してください。\n"
                    f"（無料枠の1日の上限に達している場合は、翌日にリセットされます）"
                ) from e
            raise

def _extract_retry_delay(e: Exception) -> float | None:
    try:
        details = e.args[0] if e.args else ""
        import re
        match = re.search(r"retryDelay.*?(\d+)s", str(details))
        if match:
            return float(match.group(1)) + 1
    except Exception:
        pass
    return None
