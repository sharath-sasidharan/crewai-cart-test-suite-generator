import json
from utils.loader import load_user_story


def test_load_user_story_txt(tmp_path):
	p = tmp_path / "story.txt"
	p.write_text("As a user, I want to add to cart", encoding='utf-8')
	assert "add to cart" in load_user_story(str(p))


def test_load_user_story_json_string(tmp_path):
	p = tmp_path / "story.json"
	p.write_text(json.dumps("As a user, I want to add to cart"), encoding='utf-8')
	assert "add to cart" in load_user_story(str(p))


def test_load_user_story_json_object(tmp_path):
	p = tmp_path / "story.json"
	p.write_text(json.dumps({"user_story": "As a user, I want to add to cart"}), encoding='utf-8')
	text = load_user_story(str(p))
	assert "add to cart" in text


