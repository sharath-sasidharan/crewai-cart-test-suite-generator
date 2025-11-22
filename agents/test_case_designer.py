from crewai import Agent, Task

def create_test_case_designer_agent(requirements_text):
    # Agent role: Generate test cases
    designer = Agent(
        role="Test Case Designer",
        goal="Generate detailed test cases from analyzed requirements",
        backstory="You are an experienced QA engineer who writes test cases for functional and edge scenarios."
    )

    # Task: Create test cases
    task = Task(
        description=(
            "You are given STRICT JSON requirements (array of objects). Generate exactly 20 test cases as STRICT JSON ONLY.\n"
            "CRITICAL: Your response must be ONLY a valid JSON array. No explanations, no markdown, no code blocks.\n"
            "Each test case object MUST have these exact keys:\n"
            "- title (string)\n"
            "- scenario_type (one of: 'positive', 'negative', 'boundary')\n"
            "- steps (array of strings)\n"
            "- data (object)\n"
            "- expected_result (string)\n\n"
            "MANDATORY COVERAGE REQUIREMENTS:\n"
            "- Include at least 7 positive, 7 negative, 6 boundary test cases\n"
            "- MUST cover ALL requirement IDs/titles from the input\n"
            "- For each requirement, create both positive and negative test cases\n"
            "- Include boundary conditions (limits, edge cases)\n"
            "- Use consistent test data (same product IDs, user IDs, etc.)\n"
            "- Ensure realistic e-commerce scenarios\n\n"
            f"Requirements JSON:\n{requirements_text}\n\n"
            "COVERAGE CHECKLIST - Ensure you have test cases for:\n"
            "1. Adding products to cart (positive/negative/boundary)\n"
            "2. Updating quantities (positive/negative/boundary)\n"
            "3. Removing items (positive/negative/boundary)\n"
            "4. Price calculations with tax (positive/negative/boundary)\n"
            "5. Session persistence (positive/negative/boundary)\n"
            "6. Stock limitations (positive/negative/boundary)\n"
            "7. Out-of-stock handling (negative/boundary)\n\n"
            "IMPORTANT: Respond with ONLY the JSON array, nothing else."
        ),
        expected_output=(
            "Valid JSON array with exactly 20 test case objects, each containing: title, scenario_type, steps, data, expected_result. Must comprehensively cover all requirements."
        ),
        agent=designer
    )

    return designer, task
