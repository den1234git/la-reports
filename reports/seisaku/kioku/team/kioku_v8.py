import random

# ① 記録を残す
record1 = input("最初に書いたものを入力してください：")
record2 = input("次のものを入力してください：")
record3 = input("最後に書いたものを入力してください：")

# ② 寄り道
print("寄り道：3 + 5 を計算してください：")
answer = input()
if answer == "8":
    print("正解です！")
else:
    print("不正解です。")

# ③ 辿る
print(f"記録1: {record1}")
print(f"記録2: {record2}")
print(f"記録3: {record3}")

# 質問1：「○○をそのまま書いて」
print(f"1つ目に書いたのは？: {record1}")

# 質問2：「3つから選ぶ」
print(f"2つ目に書いたのは？: {record2}, {record3}")
answer = input("1, 2, 3から番号で答えてください：")
if answer == "2":
    print("正解です！")
else:
    print("不正解です。")

# 質問3：「○○をそのまま書いて」
print(f"3つ目に書いたのは？: {record3}")

# 照合
correct_count = 0
if record1 == input("1つ目に書いたのは？: "):
    correct_count += 1
if record2 == input("2つ目に書いたのは？: "):
    correct_count += 1
if record3 == input("3つ目に書いたのは？: "):
    correct_count += 1

# 結果表示
print(f"RESULT: {correct_count}/3")
