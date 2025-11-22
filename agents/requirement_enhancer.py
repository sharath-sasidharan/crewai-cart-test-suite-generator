from crewai import Agent, Task


def create_requirement_enhancer_agent(requirements_json_text: str):
    enhancer = Agent(
        role="Requirement Enhancer",
        goal=(
            "Refine functional requirements by adding creative insights: non-functional requirements, acceptance criteria,"
            " edge cases, equivalence classes, and risks. Ensure clarity and testability."
        ),
        backstory=(
            "You are a senior QA/BA hybrid skilled in transforming raw requirements into precise, testable, and thorough specifications."
        ),
    )

    task = Task(
        description=(
            "You are given STRICT JSON representing functional requirements."
            " Return STRICT JSON ONLY as an array with the same or greater number of items (>=8). Each item should include: \n"
            "- id (string), title (string), priority (High/Medium/Low)\n"
            "- edge_cases (array of strings, expand with additional boundary/negative cases)\n"
            "- nfr (array of strings: performance, security, usability, reliability)\n"
            "- acceptance_criteria (array of strings)\n"
            "- risks (array of strings)\n\n"
            f"Requirements JSON:\n{requirements_json_text}\n\n"
            "Return only the JSON array."
        ),
        expected_output=(
            "JSON array with enriched fields: id, title, priority, edge_cases[], nfr[], acceptance_criteria[], risks[]"
        ),
        agent=enhancer,
    )

    return enhancer, task


