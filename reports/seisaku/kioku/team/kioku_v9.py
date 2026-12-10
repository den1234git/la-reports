import time

# ① 記録を残す
record1 = input("最初に書いたものを入力してください: ")
record2 = input("次に書いたものを入力してください: ")
record3 = input("最後に書いたものを入力してください: ")

# ② 寄り道
print("寄り道：3 + 5 を計算してください。")
try:
    answer = int(input("答えは: "))
    if answer == 8:
        print("正解です！")
    else:
        print("不正解です。")
except ValueError:
    print("数値を入力してください。")

# ③ 辿る
print("記録1:", record1)
print("記録2:", record2)
print("記録3:", record3)

# ① の記録をリストに格納
records = [record1, record2, record3]

# 辿る問いの準備
questions = [
    "最初に書いた記録をそのまま書いてください。",
    "2つ目に書いたのはどれ？1・2・3から番号で。",
    "最後に書いた記録をそのまま書いてください。"
]

# 正解数を初期化
correct_count = 0

# 辿る問いを順番に処理
for question in questions:
    print(question)
    answer = input("答えは: ").strip()

    # 正解判定
    if question == "2つ目に書いたのはどれ？1・2・3から番号で。":
        # 2つ目に書いたのは何番？
        if answer == "2":
            print("正解です！")
            correct_count += 1
        else:
            print("不正解です。")
    else:
        if answer == records[questions.index(question)]:
            print("正解です！")
            correct_count += 1
        else:
            print("不正解です。")

# ④ 照合
print("RESULT: {}/{}".format(correct_count, len(questions)))
