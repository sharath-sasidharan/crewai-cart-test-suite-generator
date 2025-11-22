import json
import os
from utils.validation import load_schema, validate_against_schema


def test_requirements_schema_validates_basic_list(tmp_path):
	req = [
		{"id": 1, "description": "Add to cart", "priority": "High", "category": "Functional"}
		for _ in range(8)
	]
	schema = load_schema(os.path.join('schemas', 'requirements.schema.json'))
	err = validate_against_schema(req, schema)
	assert err is None


def test_testcases_schema_validates_shape(tmp_path):
	tcs = [
		{
			"title": "Add Valid Product to Cart",
			"scenario_type": "positive",
			"steps": ["Open product", "Add to cart"],
			"data": {"product_id": "P1", "quantity": 1},
			"expected_result": "Added successfully"
		}
		for _ in range(15)
	]
	schema = load_schema(os.path.join('schemas', 'test_cases.schema.json'))
	err = validate_against_schema(tcs, schema)
	assert err is None


