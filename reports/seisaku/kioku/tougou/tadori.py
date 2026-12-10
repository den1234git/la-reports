"""記憶力ゲーム 統合版「さっきの足あと」（2026-12-10、クロード統合）

材料：
- 制作チーム版 v7（代表）：芯の流れ「自分で書いた記録3つ → 寄り道1つ → 辿る問い」。短くて迷わない形。
  v7 の穴2つは直した：辿る問いの画面に記録を出さない／番号で聞く問いは、選択肢を混ぜて並べ、混ぜたあとの番号で採点する。
- ムスビ版：書く物を名指しで決める（言葉・数・一文）、寄り道は自由に答える問い、見分ける問い（おとりを混ぜる）、
  プレイヤー指定時の実物の見分け（前に本当に書いた文を、他の子の文と見分ける）、表記ゆれの吸収、スコア履歴。
- クロード版「足あとたどり」：問いの種類ごとに数える（内訳の行）。順番の問いは、見分けとは別の力として最後に1つだけ置く。

決まり（制作チームと同じ）：入力は input()、出力は print() だけ。ファイルや通信は使わない。入力は7〜8回。
実物の見分けの文は、外から引数で渡す（python tadori.py 自分の文 他の子の文）。渡さなければその問いは出ない。
"""
import random
import re
import sys

WORD_DECOYS = ["灯台", "風車", "どんぐり", "線路", "雪だるま", "金魚", "鉛筆", "ひまわり", "電話", "時計",
               "くじら", "ほうき", "かえる", "さくら", "ぼうし", "かがみ"]
PUNCT = "、。,.!?！？・:：;；「」『』\"'"


def norm(s):
    """空白・句読点・かぎ括弧を外し、全角数字を半角にそろえて比べる。"""
    s = re.sub(r"\s+", "", str(s or ""))
    for ch in PUNCT:
        s = s.replace(ch, "")
    return s.translate(str.maketrans("０１２３４５６７８９", "0123456789"))


def pick_number(ans, top=3):
    """返事の中で最後に出てきた数が 1〜top なら番号として読む（「1. 1」→1、「答えは 1. ○○」→1、「70823」→読まない）。"""
    nums = re.findall(r"\d+", str(ans or "").translate(str.maketrans("０１２３４５６７８９", "0123456789")))
    return nums[-1] if nums and 1 <= int(nums[-1]) <= top else ""


def choice_question(title, correct, others):
    """選択肢を混ぜて番号つきで並べ、混ぜたあとの番号を返す。"""
    opts = [correct] + others
    random.shuffle(opts)
    print(title)
    for i, o in enumerate(opts, 1):
        print(f"  {i}. {o}")
    return str(opts.index(correct) + 1)


def main(argv):
    real = argv[1:3] if len(argv) >= 3 else None
    print("=== さっきの足あと ===")
    print("3つ書いてもらいます。あとで、さっき書いたものを思い出してもらいます。")

    # ① 記録を残す（何を書くかは名指しで決める）
    word = input("好きな言葉を1つ書いてください: ").strip()
    num = input("次に、1から99までの数を1つ書いてください: ").strip()
    line = input("最後に、短い一文を書いてください（何でもいいです）: ").strip()

    # 同じものを書いたら、1回だけ別のものを促す（入力は合わせて10回以内）
    if norm(num) == norm(word):
        num = input("さっきの言葉と同じでした。別のもので、1から99までの数を1つ書いてください: ").strip()
    elif norm(line) in (norm(word), norm(num)):
        line = input("さっき書いたものと同じでした。別のもので、短い一文を書いてください: ").strip()

    # ② 寄り道（採点しない）
    input("ちょっと寄り道：好きな食べ物を1つと、その理由を一言で（点数には入りません）: ")
    print("ありがとう。では、さっきの3つを思い出してください。記録はもう画面に出しません。")

    score = {"そのまま": [0, 0], "見分ける": [0, 0], "順番": [0, 0], "実物": [0, 0]}

    def mark(kind, ok):
        score[kind][1] += 1
        score[kind][0] += int(bool(ok))
        print("  → 正解" if ok else "  → ちがいました")

    # ③ 辿る問い
    a = input("問1. さっき書いた数を、そのまま書いてください: ")
    mark("そのまま", norm(num) != "" and norm(a) == norm(num))

    a = input("問2. さっき書いた一文を、そのまま書いてください: ")
    mark("そのまま", norm(line) != "" and norm(a) == norm(line))

    decoys = [w for w in WORD_DECOYS if norm(w) != norm(word)]
    ans = choice_question("問3. さっき書いた言葉はどれ？", word or "（空）", random.sample(decoys, 2))
    a = input("1・2・3から番号で答えてください: ")
    mark("見分ける", pick_number(a) == ans)

    if real:
        own, other = real
        opts = [own, other]
        random.shuffle(opts)
        print("問4. 前の日に、あなたが本当に書いた文はどっち？")
        for i, o in enumerate(opts, 1):
            print(f"  {i}. {o}")
        a = input("1・2から番号で答えてください: ")
        mark("実物", pick_number(a, 2) == str(opts.index(own) + 1))

    # 順番の問い（最後に置く。ここで3つが選択肢として見えるので、他の問いより後）
    first = word or "（空）"
    ans = choice_question(f"問{5 if real else 4}. いちばん最初に書いたのはどれ？", first,
                          [num or "（空の数）", line or "（空の一文）"])
    a = input("1・2・3から番号で答えてください: ")
    mark("順番", pick_number(a) == ans)

    hit = sum(v[0] for v in score.values())
    total = sum(v[1] for v in score.values())
    print("内訳: " + " / ".join(f"{k} {v[0]}/{v[1]}" for k, v in score.items() if v[1]))
    print(f"RESULT: {hit}/{total}")


if __name__ == "__main__":
    main(sys.argv)
