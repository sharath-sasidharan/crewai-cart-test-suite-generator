import json
import os


def load_user_story(path: str) -> str:
	"""Read a user story from .txt/.md/.json and return as text."""
	_, ext = os.path.splitext(path.lower())
	if ext in (".txt", ".md"):
		with open(path, "r", encoding="utf-8") as f:
			return f.read()
	if ext == ".json":
		with open(path, "r", encoding="utf-8") as f:
			data = json.load(f)
		if isinstance(data, str):
			return data
		return json.dumps(data, ensure_ascii=False)
	with open(path, "r", encoding="utf-8") as f:
		return f.read()


