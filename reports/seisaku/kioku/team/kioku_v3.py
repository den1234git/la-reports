import random
import time

# 記録の保存
memos = []

# 寄り道の問いのリスト
trivia_questions = [
    "1 + 1 = ?",
    "4 * 3 = ?",
    "10 - 2 = ?"
]

# 記録の質問のリスト
memory_questions = [
    "最初に書いた記録は？",
    "2回目に書いた記録は？",
    "3回目に書いた記録は？"
]

# ① 記録を残す：遊ぶ子に input() で3個書かせる（何を書かせるかは相談で決める。例：言葉・数・一文）
print("最初に書いた記録を入力してください（言葉、数、一文など）：")
for i in range(3):
    record = input(f"{i+1}回目の記録：")
    memos.append(record)

# ② 寄り道：記録と関係ない問いを1〜2個（例：簡単な計算）。採点はしてもしなくてもよい
print("\n寄り道の問い（簡単な計算）：")
trivia_answer = None
for question in trivia_questions:
    answer = input(question)
    if answer.isdigit():
        trivia_answer = int(answer)
        break

# ③ 辿る：①で書いたものについて問う（3〜4問。3問より少ないと検査で落ちる）。記録は見せ直さない。問いの形は相談で決める（例：そのまま書く／3つから選ぶ／先に書いたのはどっち）
print("\n記録についての質問：")
correct_answers = 0

for question in memory_questions:
    answer = input(question)
    if answer in memos:
        correct_answers += 1
    else:
        try:
            index = int(answer) - 1
            if 0 <= index < len(memos):
                correct_answers += 1
        except ValueError:
            pass

# ④ 照合：③の答えを①の記録とコードで照合して、最後に「RESULT: 正解数/問題数」を出す（問題数は3以上。記録を残すだけの問いは数えない）
print(f"\nRESULT: {correct_answers}/3")
