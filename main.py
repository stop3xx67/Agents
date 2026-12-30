from graph import app

goals = [
    'Calculate the annual cost of the Professional plan for 10 users, including the annual billing discount.'
    ]

for goal in goals:
    result = app.invoke({"goal": goal})
    print(result)