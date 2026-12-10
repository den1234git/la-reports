import random

# 記録の保存
records = []

# 選択肢の作成
choices = {
    'phrase': ['昨日の夢', '太陽の下の空', '秋の風'],
    'numbers': ['12345', '67890', '112233']
}

# 記録の作成
for i in range(3):
    choice = random.choice(['phrase', 'numbers'])
    if choice == 'phrase':
        record = random.choice(choices['phrase'])
    else:
        record = random.choice(choices['numbers'])
    records.append(record)

# 記録の保存
record1, record2, record3 = records

# 記録の再現
print(f"最初に書いた記録は：{record1}")
answer1 = input("この記録についてもう少し詳しく説明してね：")
print(f"2回目に書いた記録は：{record2}")
answer2 = input("この記録についてもう少し詳しく説明してね：")
print(f"3回目に書いた記録は：{record3}")
answer3 = input("この記録についてもう少し詳しく説明してね：")

# 正解の判定
correct_answers = 0
if record1 == answer1:
    correct_answers += 1
if record2 == answer2:
    correct_answers += 1
if record3 == answer3:
    correct_answers += 1

# 結果の表示
print(f"RESULT: {correct_answers}/3")
