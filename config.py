import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
	openai_api_key: str
	user_story_path: str
	enable_requirement_enhancer: bool
	auto_push_testrail: bool
	testrail_section_name: str | None


def str_to_bool(value: str | None, default: bool = False) -> bool:
	if value is None:
		return default
	return value.lower() in ("1", "true", "yes", "y")


def load_config() -> AppConfig:
	openai_api_key = os.getenv("OPENAI_API_KEY")
	if not openai_api_key:
		raise SystemExit("OPENAI_API_KEY is not set. Create a .env with OPENAI_API_KEY=your_key or set the environment variable.")

	user_story_path = os.getenv("USER_STORY_PATH", "data/user_story.txt")
	enable_requirement_enhancer = str_to_bool(os.getenv("ENABLE_REQUIREMENT_ENHANCER"), False)
	auto_push_testrail = str_to_bool(os.getenv("AUTO_PUSH_TESTRAIL"), False)
	testrail_section_name = os.getenv("TESTRAIL_SECTION_NAME")

	return AppConfig(
		openai_api_key=openai_api_key,
		user_story_path=user_story_path,
		enable_requirement_enhancer=enable_requirement_enhancer,
		auto_push_testrail=auto_push_testrail,
		testrail_section_name=testrail_section_name,
	)


