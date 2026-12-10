import time

# ① 記録を残す：遊ぶ子に input() で3個書かせる（何を書かせるかは相談で決める。例：言葉・数・一文）
records = []
for i in range(3):
    record = input(f"{i+1}回目の記録（言葉、数、一文など）：")
    records.append(record)

# ② 寄り道：記録と関係ない問いを1〜2個（例：簡単な計算）。採点はしてもしなくてもよい
trivia_questions = [
    "48と27を足すと？",
    "1から9までの数字を1つ書け。"
]

# ③ 辿る：①で書いたものについて問う（3〜4問。3問より少ないと検査で落ちる）。記録は見せ直さない。問いの形は相談で決める（例：そのまま書く／3つから選ぶ／先に書いたのはどっち）
memory_questions = [
    "最初に書いた記録は？",
    "2回目に書いた記録は？",
    "3回目に書いた記録は？",
    "「七」を含む記録はどれですか？「1」「2」「3」で答えてください。",
    "桁が2つの数字になった記録はどれですか？「1」「2」「3」で答えてください。"
]

# ④ 照合：③の答えを①の記録とコードで照合して、最後に「RESULT: 正解数/問題数」を出す（問題数は3以上。記録を残すだけの問いは数えない）
correct_answers = 0

for question in memory_questions:
    if question == "48と27を足すと？":
        answer = input(question)
        if answer.isdigit() and int(answer) == 75:
            correct_answers += 1
    elif question == "1から9までの数字を1つ書け。":
        answer = input(question)
        if answer.isdigit() and 1 <= int(answer) <= 9:
            correct_answers += 1
    else:
        answer = input(question)
        if answer in records:
            correct_answers += 1
        else:
            try:
                index = int(answer) - 1
                if 0 <= index < len(records):
                    correct_answers += 1
            except ValueError:
                pass

print(f"\nRESULT: {correct_answers}/5")
