import json
from jsonschema import validate as jsonschema_validate, ValidationError


def load_schema(path: str):
	with open(path, 'r', encoding='utf-8') as f:
		return json.load(f)


def validate_against_schema(instance, schema):
	try:
		jsonschema_validate(instance=instance, schema=schema)
		return None
	except ValidationError as e:
		return str(e)


