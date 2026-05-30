with open("todo.md", "r", encoding="utf-8") as f:
    content = f.read()
print("当前 todo.md 内容:")
print("=" * 60)
print(content)
print("=" * 60)
utils.set_state(success=True, content=content)