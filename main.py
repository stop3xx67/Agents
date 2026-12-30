from graph import app

goals = [
    'Read the nonexistent.txt file repeatedly until it is found. Do not use other tools.'
    ]

for goal in goals:
    result = app.invoke({"goal": goal})
    print(result)