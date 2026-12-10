import time

# ① 記録を残す
record1 = input("今、頭に浮かんだ言葉を1つ書いてください：")
record2 = input("5から7までの数字の中から、3つ選び順番に並べてください：")
record3 = input("数分前に自分がしたことを1文書いてください：")

# ② 寄り道
answer1 = input("23と19を足す：")

# ③ 辿る
# 1回目の記録をそのまま書く
print("1回目の記録：", record1)
answer2 = input("13を含む記録はどれか、1〜3で：")

# 2回目の記録の最初の1個字と一致すれば OK
record2_first_char = record2[0]
if answer2 == record2_first_char:
    print("1点です。")
else:
    print("不正解です。")

# 3回目の記録の最後の桁を書いてください
print("3回目の記録：", record3)
answer3 = input("3回目の記録の最後の桁を書いてください：")

# ④ 照合
correct_answers = 0
if record1.strip() == answer1.strip():
    correct_answers += 1
if record2_first_char == answer2:
    correct_answers += 1
if record3[-1].strip() == answer3.strip():
    correct_answers += 1

print("RESULT:", correct_answers, "/ 3")
