from graph import app

goals = [
    'Find information about the CloudDesk refund policy.',
    'Calculate the annual subscription cost for 10 users.',
    'Describe the CloudDesk pricing model.'
    ]

for goal in goals:
    result = app.invoke({"goal": goal})
    print(result)