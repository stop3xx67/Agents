from graph import app

goals = [
    'How much does the Professional plan cost?',
    'Calculate 29 * 10',
    'Read the entire pricing.txt file'
    ]

for goal in goals:
    result = app.invoke({"goal": goal})
    print(result)