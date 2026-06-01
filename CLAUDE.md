# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# アプリ起動
streamlit run app.py

# パッケージインストール
pip install -r requirements.txt

# インストール確認
pip show streamlit google-generativeai python-dotenv
```

## Architecture

`app.py` が唯一のエントリポイントで、サイドバーの `st.radio` でツールを切り替える単一ページ構成。`tools/` 以下の各モジュールはプロンプト組み立てのみを担い、API呼び出しは `tools/gemini_client.py` の `generate(prompt: str) -> str` に一本化されている。

APIキーの優先順位: `.env` ファイルの `GEMINI_API_KEY` → サイドバー入力欄（入力時に `os.environ` へ上書き）。

## UIパターン

全ツールで統一されているパターン:
- 必須入力の空チェック → `st.warning`
- API呼び出しは `with st.spinner(...)` でラップ
- 結果は `st.markdown(result)` で表示
- `st.download_button` でファイルダウンロードを提供
- 例外は `except Exception as e` で `st.error` に表示

## 新しいツールを追加する手順

1. `tools/` に新しい `.py` ファイルを作成し、`from .gemini_client import generate` を使ってプロンプトを組み立てる関数を実装する
2. `app.py` の `TOOLS` dict に `"アイコン ツール名": "key"` を追加する
3. `app.py` 末尾に `elif selected_tool == "key":` ブロックで上記UIパターンに沿ったUIと呼び出しを追加する
