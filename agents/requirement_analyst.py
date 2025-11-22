from crewai import Agent, Task

def create_requirements_analyst_agent(user_story_text):
    # Agent role: Extract testable requirements from user story
    analyst = Agent(
        role="Requirements Analyst",
        goal="Extract testable requirements from e-commerce user stories",
        backstory="You are a QA-focused business analyst skilled at analyzing user stories."
    )

    # Task: Analyze user story
    task = Task(
        description=(
            "Analyze the user story below and return STRICT JSON ONLY (no prose).\n"
            "Output must be a JSON array with at least 8 items. Each item must be an object with keys:\n"
            "- id (string like 'FR-001')\n"
            "- title (string)\n"
            "- priority (one of: High, Medium, Low)\n"
            "- edge_cases (array of strings)\n\n"
            f"User story:\n{user_story_text}\n\n"
            "Return only the JSON array."
        ),
        expected_output=(
            "JSON array: [{id, title, priority, edge_cases[]}, ...] with 8+ items."
        ),
        agent=analyst
    )

    return analyst, task
