with open("todo.md", "r", encoding="utf-8") as f:
    content = f.read()
print("当前 todo.md 内容:")
print(content)
utils.set_state(success=True, current_content=content)