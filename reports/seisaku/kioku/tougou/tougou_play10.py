"""統合版「さっきの足あと」を制作チームの席で合計10回遊ばせる。
条件は前の2つの版の10回とそろえる：夕凪4・星月3・巌3、帳面あり（それまでの画面が全部見える）、巌は granite-code:8b、
1行で答える指示、席が変わるたびに前の子を Ollama からおろす。
プレイヤーの実物の文（ムスビ版の writings_pool.json）を引数で渡し、スコア履歴を tougou/scores.jsonl に残す。"""
import json, queue, random, re, subprocess, sys, threading, time
from datetime import datetime
from pathlib import Path
import requests
sys.stdout.reconfigure(encoding="utf-8")

GAME = Path(r"F:\ai_agent\server\seisaku\kioku\tougou\tadori.py")
POOL = Path(r"F:\ai_agent\server\seisaku\kioku\musubi\writings_pool.json")
SCORES = GAME.parent / "scores.jsonl"
LOGS = GAME.parent / "logs"
MODELS = {"夕凪": "sougoshitsumon:latest", "巌": "granite-code:8b", "星月": "qwen2.5-coder:7b"}
PLAN = [("夕凪", 4), ("星月", 3), ("巌", 3)]
RULE = "返事は答えだけを1行で書いてください。説明はいりません。"
pool = json.loads(POOL.read_text(encoding="utf-8"))


def first_line(s):
    s = re.sub(r"<think>.*?</think>", "", s or "", flags=re.DOTALL).split("<think>")[0]
    return next((ln.strip()[:120] for ln in s.splitlines() if ln.strip()), "わからない")


def ask(model, screen):
    r = requests.post("http://localhost:11434/api/chat", timeout=900, json={
        "model": model, "stream": False, "options": {"temperature": 0.7, "num_predict": 600, "num_ctx": 4096},
        "messages": [{"role": "user", "content": "あなたはテキストのゲームを遊んでいます。これまでの画面：\n"
                      + screen[-3000:] + "\n\n今聞かれていることに答えてください。" + RULE}]})
    r.raise_for_status()
    return first_line(r.json()["message"]["content"])


def play(seat):
    own = random.choice([w["text"] for w in pool if w["author"] == seat])
    other = random.choice([w["text"] for w in pool if w["author"] != seat])
    p = subprocess.Popen([sys.executable, "-u", "-X", "utf8", str(GAME), own, other], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    q = queue.Queue()
    threading.Thread(target=lambda: [q.put(c) for c in iter(lambda: p.stdout.read(1), "")], daemon=True).start()
    screen = ""
    for _ in range(10):
        quiet = time.time()
        while time.time() - quiet < 1.5:
            try:
                screen += q.get(timeout=0.1); quiet = time.time()
            except queue.Empty:
                if p.poll() is not None:
                    break
        if p.poll() is not None:
            break
        a = ask(MODELS[seat], screen)
        screen += a + "\n"
        p.stdin.write(a + "\n"); p.stdin.flush()
    p.wait(timeout=30)
    while not q.empty():
        screen += q.get()
    return screen


LOGS.mkdir(exist_ok=True)
n, summary = 0, {}
for seat, times in PLAN:
    for _ in range(times):
        n += 1
        t = time.time()
        screen = play(seat)
        (LOGS / f"tadori_{datetime.now():%Y%m%d-%H%M%S}_{seat}.txt").write_text(screen, encoding="utf-8")
        res = re.findall(r"RESULT:\s*(\d+)/(\d+)", screen)
        parts = dict((k, (int(a), int(b))) for k, a, b in re.findall(r"(そのまま|見分ける|順番|実物) (\d+)/(\d+)", screen))
        rec = {"ts": datetime.now().astimezone().isoformat(timespec="seconds"), "player": seat,
               "result": res[-1] if res else None, "parts": parts}
        SCORES.write_text((SCORES.read_text(encoding="utf-8") if SCORES.exists() else "")
                          + json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
        s = summary.setdefault(seat, {})
        for k, (a, b) in parts.items():
            s.setdefault(k, [0, 0]); s[k][0] += a; s[k][1] += b
        print(f"{n:2d}回目 {seat} {round(time.time() - t)}秒 RESULT {'/'.join(res[-1]) if res else '（出ず）'} "
              + " ".join(f"{k} {a}/{b}" for k, (a, b) in parts.items()), flush=True)
    requests.post("http://127.0.0.1:11434/api/generate", json={"model": MODELS[seat], "keep_alive": 0}, timeout=60)

print("\n=== まとめ ===")
for seat, s in summary.items():
    tot = [sum(v[0] for v in s.values()), sum(v[1] for v in s.values())]
    print(f"{seat}: 合計 {tot[0]}/{tot[1]} / " + " ".join(f"{k} {v[0]}/{v[1]}" for k, v in s.items()), flush=True)
