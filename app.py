import os
import random
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
from dotenv import load_dotenv

# ============== .env 読み込み ==============
load_dotenv()

# ============== Gemini 設定 ==============
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not GEMINI_API_KEY:
    print("⚠️ Warning: GEMINI_API_KEY/GOOGLE_API_KEY が未設定です。.env にキーを入れてください。")
genai.configure(api_key=GEMINI_API_KEY)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

def call_gemini(prompt: str) -> str:
    """Geminiへ投げて、確実にテキストを回収する"""
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        resp = model.generate_content(prompt)

        # 1) .text
        if getattr(resp, "text", None):
            t = resp.text.strip()
            if t:
                return t

        # 2) candidates → parts
        if getattr(resp, "candidates", None):
            for c in resp.candidates:
                content = getattr(c, "content", None)
                parts = getattr(content, "parts", None) if content else None
                if parts:
                    for p in parts:
                        if getattr(p, "text", None):
                            t = p.text.strip()
                            if t:
                                return t

        # 3) ブロック理由
        fb = getattr(resp, "prompt_feedback", None)
        if fb and getattr(fb, "block_reason", None):
            return f"(ブロック: {fb.block_reason})"

        return "(空の応答)"
    except Exception as e:
        return f"(エラー) {e}"

# ============== Flask ==============
app = Flask(__name__)

@app.route("/")
def home():
    return render_template("top/top.html")

# --- 話題ジェネレーター (Gemini + 自由指示) ---
@app.route("/wadai")
def topics_page():
    return render_template("wadai/wadai1.html")

@app.route("/wadai/wadai1/random")
def topics_random():
    mode = request.args.get("mode") or "指定なし"
    relation = request.args.get("relation") or "指定なし"
    tone = request.args.get("tone") or "指定なし"
    q = (request.args.get("q") or "").strip()  # ← 自由指示

    # 自由指示がある場合は、それを最優先で反映（安全条件は維持）
    extra = f"\nユーザーの自由指示: {q}\n" if q else ""

    prompt = f"""
あなたは飲み会を安全かつフレンドリーに盛り上げる日本語の話題メーカーです。
出力は1つの短い話題だけを、文末に句読点をつけずに出してください（30〜50文字程度）。
下ネタ・飲酒の強要・ハラスメント・差別は避け、誰でも答えやすい内容にしてください。
{extra}
条件:
- モード: {mode}（大学生/社会人のどちらか。指定なしなら誰でも）
- 関係性: {relation}（先輩-後輩/同僚/友人）
- トーン: {tone}（共感系/前向き/くだらない）

例（真似しすぎない）:
最近“深夜テンション”で笑った出来事は何
"""
    text = call_gemini(prompt)
    return jsonify({"text": text})
    

# --- 乾杯メーカー (Gemini + 自由指示) ---
@app.route("/kampai")
def toasts_page():
    return render_template("kampai/kampai1.html")

@app.route("/kampai/kampai1/random")
def toasts_random():
    scene = request.args.get("scene") or "指定なし"
    tone = request.args.get("tone") or "指定なし"
    q = (request.args.get("q") or "").strip()

    extra = f"\nユーザーの自由指示: {q}\n" if q else ""

    prompt = f"""
あなたは日本語の乾杯スピーチ職人です。
シーン「{scene}」に合う、ポジティブで安全な乾杯の一言を1つだけ出力してください。
- 長さは40〜60文字程度
- 強要的な表現や下ネタは避ける
- 誰でも言いやすい、カジュアル敬語
- 末尾に「乾杯！」で締める
{extra}
条件:
- トーン: {tone}（めでたい/自虐）
"""
    text = call_gemini(prompt)
    return jsonify({"text": text})

# --- 帰宅の言い訳 (Gemini + 自由指示) ---
@app.route("/iiwake")
def excuses_page():
    return render_template("iiwake/iiwake1.html")

@app.route("/iiwake/iiwake1/random")
def excuses_random():
    category = request.args.get("category") or "指定なし"
    q = (request.args.get("q") or "").strip()

    extra = f"\nユーザーの自由指示: {q}\n" if q else ""

    prompt = f"""
あなたは日本語で礼儀正しい“お開きの一言”を作ります。
タイプ「{category}」（体調系/予定系/家族系/ユーモア系）に合う、角が立たない帰宅の一言を1つだけ生成。
- 30〜50文字
- 相手を立てて、強要や圧を避ける
- ため口は避け、やわらかい敬語
- 文末に句点をつける
{extra}
"""
    text = call_gemini(prompt)
    return jsonify({"text": text})

# --- 飲みゲー ---
@app.route("/nomige-_top")
def games_top_page():
    return render_template("nomige-/nomige-_top.html")

# --- のみげー（紹介ページ） ---
@app.route("/nomige-_shokai")
def games_shokai_page():
    return render_template("nomige-/nomige-_shokai.html")

@app.route("/nomige-/nomige-_shokai/random")
def games_shokai_random():
    # 条件の取得
    duration = request.args.get("duration") or "指定なし"
    popularity = request.args.get("popularity") or "指定なし"
    q = (request.args.get("q") or "").strip()

    extra = f"\nユーザーの自由指示: {q}\n" if q else ""

    prompt = f"""
あなたは安全で盛り上がる飲み会ゲームの専門家です。
以下の条件に合う飲み会ゲームを1つだけ紹介し、その名前と簡単なルールを箇条書きではなく文章でわかりやすく説明してください。

### 出力形式の要件
1.  飲みゲームの名前を最初の行に、必ず【】で囲んで出力してください。
2.  2行目以降に、そのゲームのルールを説明してください。
3.  下ネタ、飲酒の強要、ハラスメントを含むゲームは絶対に避けてください。
4.  出力は日本語のみとし、合計100文字程度で簡潔にまとめてください。

### 条件
- プレイ時間: {duration}（長時間かかる/短時間でできる）
- 定番度: {popularity}（定番の飲みゲー/マイナーな飲みゲー）
{extra}

例：
【私は誰でしょうゲーム】
参加者全員がお題の人物（芸能人や歴史上の人物など）を思い浮かべ、順番にヒントを出し合い、誰が誰の人物を当てられるか競うゲームです。
"""
    text = call_gemini(prompt)
    return jsonify({"text": text})

# --- のみげー（ローカルガチャ） ---
@app.route("/nomige-_gacha")
def games_gacha_page():
    return render_template("nomige-/nomige-_gacha.html")

@app.route("/nomige-/nomige-_gacha/random")
def games_gacha_random():
    g = random.choice(DRINKING_GAMES)
    return jsonify(g)

# --- のみげー（ローカルリスト） ---

DRINKING_GAMES = [
    {"name": "キングスカップ", "rules": "トランプを使ったゲーム。カードを引くたびに指定されたルールに従って飲み物を飲んだり、ミニゲームをしたりする。"},
    {"name": "架空の友人紹介ゲーム", "rules": "各自が実在しない「架空の友人」を一人設定し、その友人の個性的な特徴や最近あった出来事を語ります。他の人は質問したり、本当にいそうか議論しながら、最も魅力的な架空の友人を見つけましょう。"},
    {"name": "ピンポンパンゲーム", "rules": "輪になり、「ピン → ポン → パン」の順で指名リレーを続け、噛む・詰まる・順番ミスで飲む。"},
    {"name": "山手線停止ゲーム", "rules": "スマホのランダム停止アプリやBGMを使い、止まった瞬間に指されていた人／発言者が飲む。"},
    {"name": "ワードウルフ飲み", "rules": "お題が1人だけ違う「ウルフ」を探す。多数派が負けたら飲む。少数派は当てられたら飲む。"},
    {"name": "NGワードゲーム", "rules": "各プレイヤーに“言ってはいけない言葉”を割り当て、言ってしまったら即飲み。"},
    {"name": "ジェスチャーしりとり", "rules": "言葉を使わずジェスチャーでしりとりし、伝わらなかったり途切れたら飲む。"},
    {"name": "3・6・9・12ゲーム", "rules": "3の倍数や“3”のつく数を言うときに拍手。ミスしたら飲む。12の倍数などローカル追加も可。"},
    {"name": "セブン（7の倍数ゲーム）", "rules": "順番に数字を言い、7の倍数・7のつく数字は「セブン」と言う。間違えたら飲む。"},
    {"name": "クイズ王飲み", "rules": "出題者がテーマ自由でクイズを出す。最下位の人が飲む。難易度調整で盛り上がる。"},
    {"name": "イントロ逆再生当てゲーム", "rules": "逆再生した楽曲を聞いて曲名を当てる。外した人が飲む。アプリ活用で簡単。"}
]

if __name__ == "__main__":
    app.run(debug=True)
