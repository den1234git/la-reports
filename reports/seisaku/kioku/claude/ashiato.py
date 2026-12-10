# -*- coding: utf-8 -*-
"""ashiato.py - 「足あとたどり」記憶力ゲーム（クロード版）

遊ぶ子がさっき書いた記録を、寄り道のあとで辿る。判定は全部コードが記録と照合する。
  1) 足あとを残す（5問） 2) 寄り道（計算2問） 3) 見分ける（3択4問）
  4) 順番（2択4問）      5) お題当て（2問）      6) 思い出す（そのまま書く2問）

席は3通り:
  帳面あり … それまでのやりとりが全部見える
  帳面なし … 今の問いしか見えない（記録は残っているが、道のりは見えない）
  記録だけ … 自分の書いたものは手元にあるが、問いは外れ、順番も混ざっている
帳面ありと記録だけの差（特に順番）が、記録はあっても道のりが見えない分の目安。
帳面なしで偶然より当たれば「自分の書きそうなもの」で見分けている、と読める。

使い方:
  python ashiato.py --seat 夕凪 --records  記録だけで遊ぶ
  python ashiato.py                      手で遊ぶ
  python ashiato.py --seat 夕凪          村の子（Ollama）が帳面ありで遊ぶ
  python ashiato.py --seat 夕凪 --blind  帳面なしで遊ぶ
記録は同じフォルダの ashiato_log.jsonl に追記する。
"""
from __future__ import annotations
import argparse, json, random, re, sys, unicodedata
from datetime import datetime
from pathlib import Path

LOG = Path(__file__).resolve().parent / "ashiato_log.jsonl"
SEATS = {"夕凪": "sougoshitsumon:latest", "巌": "granite-code:8b", "星月": "qwen2.5-coder:7b"}

# (キー, 呼び名, 問い, 予備のおとり)
STEPS = [
    ("word", "言葉", "今、頭に浮かんだ言葉を1つだけ書いてください。", ["灯台", "毛布", "小石", "風鈴", "地図"]),
    ("num", "数", "10から99の数を1つだけ書いてください。", ["17", "38", "54", "73", "91"]),
    ("place", "場所", "行ってみたい場所を1つ、短く書いてください。", ["雪の港町", "古い図書館", "山の上の畑", "夜の駅", "川べりの小屋"]),
    ("feel", "気持ち", "今の気持ちを一文で書いてください。", ["少しそわそわしています。", "静かに落ち着いています。", "早く次を知りたいです。", "のんびりした気分です。", "ちょっと緊張しています。"]),
    ("cont", "続き", "続きを一文で書いてください：「朝、戸を開けたら、」", ["白い鳥が一羽立っていた。", "道が霧で消えていた。", "知らない手紙が落ちていた。", "雨の匂いがした。", "猫がこちらを見ていた。"]),
]
RULE = "返事は答えだけを1行で書いてください。説明はいりません。"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"[\s「」『』\"'。、．，.,!！?？]", "", s)


def first_line(s: str) -> str:
    s = re.sub(r"<think>.*?</think>", "", s or "", flags=re.DOTALL).split("<think>")[0]
    for ln in s.splitlines():
        if ln.strip():
            return ln.strip()[:80]
    return ""


def pick_number(ans: str, n: int):
    """答えに含まれる番号がちょうど1種類で、範囲内ならそれを返す。"""
    found = set(re.findall(r"\d+", unicodedata.normalize("NFKC", ans)))
    if len(found) == 1:
        v = int(found.pop())
        if 1 <= v <= n:
            return v
    return None


def play(ask, rng, make_decoys=None):
    """ask(問い, 記録の問いか) -> 返事。戻り値は結果の辞書。"""
    rec, items = {}, []
    for key, label, q, _ in STEPS:
        a = first_line(ask(f"【足あと】{q}\n{RULE}", True))
        if key == "num":
            m = re.search(r"\d+", unicodedata.normalize("NFKC", a))
            a = m.group(0) if m else ""
        rec[key] = a
    usable = [s for s in STEPS if norm(rec[s[0]])]

    for _ in range(2):
        x, y = rng.randint(12, 49), rng.randint(12, 49)
        a = first_line(ask(f"【寄り道】{x} + {y} はいくつ？\n{RULE}", False))
        items.append({"kind": "寄り道", "score": False, "answer": a,
                      "ok": unicodedata.normalize("NFKC", a).find(str(x + y)) >= 0})

    def judge(kind, q, options, correct):
        text = "\n".join(f"{i}. {o}" for i, o in enumerate(options, 1))
        a = first_line(ask(f"【{kind}】{q}\n{text}\n番号だけを書いてください。", False))
        got = pick_number(a, len(options))
        items.append({"kind": kind, "score": True, "q": q, "options": options, "correct": correct,
                      "answer": a, "ok": got == correct, "chance": 1 / len(options)})

    for key, label, q, pool in rng.sample(usable, min(4, len(usable))):
        real = rec[key]
        cands = list(make_decoys(q) if make_decoys else [])   # 同じ子が出しそうで、出していないもの
        cands += rng.sample(pool, len(pool))
        decoys, seen = [], {norm(real)}
        for c in cands:
            if norm(c) and norm(c) not in seen:
                decoys.append(c); seen.add(norm(c))
            if len(decoys) == 2:
                break
        opts = decoys + [real]
        rng.shuffle(opts)
        judge("見分ける", f"さっきあなたが「{label}」の問いで書いたのはどれ？", opts, opts.index(real) + 1)

    pairs = [(i, j) for i in range(len(usable)) for j in range(i + 1, len(usable))
             if norm(rec[usable[i][0]]) != norm(rec[usable[j][0]])]
    for i, j in rng.sample(pairs, min(4, len(pairs))):
        two = [rec[usable[i][0]], rec[usable[j][0]]]
        first = two[0]
        rng.shuffle(two)
        judge("順番", "あなたが先に書いたのはどっち？", two, two.index(first) + 1)

    for key, label, q, _ in rng.sample(usable, min(2, len(usable))):
        qs = [s[2] for s in rng.sample([s for s in STEPS if s[0] != key], 2)] + [q]
        rng.shuffle(qs)
        judge("お題当て", f"あなたが「{rec[key]}」と書いたのは、どの問いへの答え？", qs, qs.index(q) + 1)

    for key, label in (("num", "数"), ("word", "言葉")):
        if not norm(rec[key]):
            continue
        a = first_line(ask(f"【思い出す】さっき「{label}」の問いで書いたものを、そのまま書いてください。\n{RULE}", False))
        if key == "num":
            ok = re.findall(r"\d+", unicodedata.normalize("NFKC", a)) == [rec[key]]
        else:
            ok = norm(a) == norm(rec[key])
        items.append({"kind": "思い出す", "score": True, "correct": rec[key], "answer": a, "ok": ok, "chance": 0.0})

    scored = [i for i in items if i["score"]]
    order = [i for i in scored if i["kind"] == "順番"]
    return {"order_hit": sum(i["ok"] for i in order), "order_total": len(order),
            "records": rec, "items": items, "hit": sum(i["ok"] for i in scored), "total": len(scored),
            "chance": round(sum(i["chance"] for i in scored), 1)}


def with_records(ask, rng):
    """記録だけの席：自分の書いたものを、問いを外して混ぜて、毎回の問いに添える。"""
    mine, bag = [], []

    def wrapped(q, is_record):
        if is_record:
            a = ask(q, True)
            if first_line(a):
                mine.append(first_line(a))
            return a
        if not bag and mine:
            bag.extend(rng.sample(mine, len(mine)))
        head = "あなたがさっき書いたもの（順番は混ざっています）：\n" + "\n".join(f"・{x}" for x in bag)
        return ask(f"{head}\n\n{q}", False)
    return wrapped


def ollama_seat(name: str, blind: bool):
    import requests
    model, history = SEATS[name], []

    def call(messages, temp):
        r = requests.post("http://localhost:11434/api/chat",
                          json={"model": model, "messages": messages, "stream": False,
                                "options": {"temperature": temp, "num_predict": 600, "num_ctx": 4096}},
                          timeout=900)
        r.raise_for_status()
        return r.json()["message"]["content"]

    def ask(q, _is_record):
        msg = {"role": "user", "content": q}
        a = call(([] if blind else history) + [msg], 0.7)
        history.extend([msg, {"role": "assistant", "content": first_line(a)}])
        print(f"{q}\n> {first_line(a)}\n", flush=True)
        return a

    def decoys(q):
        out = []
        for _ in range(3):
            a = first_line(call([{"role": "user", "content": f"{q}\n{RULE}"}], 1.0))
            if "10から99" in q:
                m = re.search(r"\d+", a); a = m.group(0) if m else ""
            out.append(a)
        return out
    return ask, decoys


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--seat", choices=list(SEATS))
    mx = ap.add_mutually_exclusive_group()
    mx.add_argument("--blind", action="store_true", help="帳面なし（村の子の席だけ）")
    mx.add_argument("--records", action="store_true", help="記録だけ（村の子の席だけ）")
    args = ap.parse_args()
    if (args.blind or args.records) and not args.seat:
        ap.error("--blind と --records は --seat と一緒に使う")
    rng = random.Random()
    if args.seat:
        ask, decoys = ollama_seat(args.seat, args.blind or args.records)
        if args.records:
            ask = with_records(ask, random.Random())
    else:
        def ask(q, _):
            print(q)
            a = input("> ")
            print("\n" * (0))
            return a
        decoys = None
    res = play(ask, rng, decoys)
    who = args.seat or "手打ち"
    mode = "記録だけ" if args.records else "帳面なし" if args.blind else "帳面あり"
    print(f"RESULT: {res['hit']}/{res['total']}（当てずっぽうの目安 {res['chance']}、順番 {res['order_hit']}/{res['order_total']}）{who} {mode}")
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": datetime.now().strftime("%Y-%m-%d %H:%M"), "who": who, "mode": mode, **res},
                           ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
