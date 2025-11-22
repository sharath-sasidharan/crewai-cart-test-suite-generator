from crewai import Crew
from dotenv import load_dotenv
import os
import json
import logging
from agents.requirement_analyst import create_requirements_analyst_agent
from agents.requirement_enhancer import create_requirement_enhancer_agent
from agents.test_case_designer import create_test_case_designer_agent

# Step 0: Load environment variables
load_dotenv()
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
if not os.getenv("OPENAI_API_KEY"):
    logging.error("OPENAI_API_KEY is not set. Create a .env with OPENAI_API_KEY=your_key or set the environment variable.")
    raise SystemExit(1)

# Step 1: Load user story (support .txt, .md, .json)
def load_user_story(path: str) -> str:
    _, ext = os.path.splitext(path.lower())
    if ext in (".txt", ".md"):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    if ext == ".json":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Accept either a string story or a structured object and stringify
        if isinstance(data, str):
            return data
        return json.dumps(data, ensure_ascii=False)
    # Fallback treat as text
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

user_story_path = os.getenv("USER_STORY_PATH", "data/user_story.txt")
user_story_text = load_user_story(user_story_path)

# Generate a hash of the user story for caching
import hashlib
user_story_hash = hashlib.md5(user_story_text.encode('utf-8')).hexdigest()
cache_file = f"output/test_cases_{user_story_hash[:8]}.json"

def load_cached_test_cases():
    """Load test cases from cache if they exist and are valid."""
    if os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                cached_data = json.load(f)
                if isinstance(cached_data, list) and len(cached_data) >= 15:
                    logging.info("Found valid cached test cases. Using cached version.")
                    return cached_data
        except Exception as e:
            logging.warning("Failed to load cached test cases: %s", e)
    return None

def save_test_cases_to_cache(test_cases):
    """Save test cases to cache for future use."""
    try:
        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(test_cases, f, indent=4, ensure_ascii=False)
        logging.info("Test cases saved to cache: %s", cache_file)
    except Exception as e:
        logging.warning("Failed to save test cases to cache: %s", e)

def validate_test_case_coverage(test_cases, user_story_text):
    """Validate that test cases properly cover the user story requirements."""
    required_coverage = [
        "add", "product", "cart",
        "update", "quantity", 
        "remove", "item",
        "total", "price", "tax",
        "persist", "session",
        "maximum", "limit",
        "out", "stock"
    ]
    
    test_case_text = " ".join([case.get("title", "") + " " + case.get("expected_result", "") for case in test_cases]).lower()
    
    missing_coverage = []
    for keyword in required_coverage:
        if keyword not in test_case_text:
            missing_coverage.append(keyword)
    
    if missing_coverage:
        logging.warning("Test cases may be missing coverage for: %s", ", ".join(missing_coverage))
    else:
        logging.info("Test cases appear to have good coverage of user story requirements")
    
    return len(missing_coverage) == 0

def _to_text(possible_output):
    raw_candidate = getattr(possible_output, "raw", None)
    if raw_candidate is not None:
        return raw_candidate
    output_candidate = getattr(possible_output, "output", None)
    if output_candidate is not None:
        return output_candidate
    return str(possible_output)

def extract_json_from_response(text):
    """Extract JSON from response text, handling common formatting issues."""
    import re
    
    # Remove any markdown code blocks
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    
    # Find JSON array start and end
    start_idx = text.find('[')
    end_idx = text.rfind(']')
    
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        json_str = text[start_idx:end_idx + 1]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
    
    # If no array found, try to find any JSON object
    start_idx = text.find('{')
    end_idx = text.rfind('}')
    
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        json_str = text[start_idx:end_idx + 1]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
    
    return None

# Step 2: Initialize Requirements Analyst Agent
analyst_agent, analyst_task = create_requirements_analyst_agent(user_story_text)

# Step 3: Run Requirements Analyst (with friendly error handling)
crew_analyst = Crew(agents=[analyst_agent], tasks=[analyst_task], process="sequential")
try:
    requirements_output = crew_analyst.kickoff()
except Exception as e:
    logging.error("Failed while extracting requirements. Likely API quota/LLM error.")
    logging.error(str(e))
    raise SystemExit(1)
requirements_text = _to_text(requirements_output)
# Parse requirements JSON and enforce schema
try:
    requirements_json = json.loads(requirements_text)
    if not isinstance(requirements_json, list) or len(requirements_json) < 8:
        raise ValueError("Requirements must be a JSON array with at least 8 items")
except Exception as e:
    logging.error("Requirements are not valid JSON in the expected schema: %s", e)
    raise SystemExit(1)
print("=== Extracted Requirements (JSON) ===")
print(json.dumps(requirements_json, indent=2))

# Optional Step 3b: Enhance requirements (creative analysis)
if os.getenv("ENABLE_REQUIREMENT_ENHANCER", "false").lower() in ("1", "true", "yes"): 
    enhancer_agent, enhancer_task = create_requirement_enhancer_agent(json.dumps(requirements_json, ensure_ascii=False))
    crew_enhancer = Crew(agents=[enhancer_agent], tasks=[enhancer_task], process="sequential")
    try:
        enhanced_output = crew_enhancer.kickoff()
        enhanced_text = _to_text(enhanced_output)
        enhanced_json = json.loads(enhanced_text)
        if isinstance(enhanced_json, list) and len(enhanced_json) >= len(requirements_json):
            requirements_json = enhanced_json
            print("[INFO] Requirements enhanced by Requirement Enhancer agent.")
    except Exception as e:
        logging.warning("Requirement enhancement skipped due to error: %s", e)

# Step 4: Check for cached test cases first
cached_test_cases = load_cached_test_cases()
if cached_test_cases and not os.getenv("FORCE_REGENERATE", "false").lower() in ("1", "true", "yes"):
    test_cases_json = cached_test_cases
    logging.info("Using cached test cases. Set FORCE_REGENERATE=true to regenerate.")
else:
    # Step 5: Initialize Test Case Designer Agent with structured JSON
    designer_agent, designer_task = create_test_case_designer_agent(json.dumps(requirements_json, ensure_ascii=False))
    crew_designer = Crew(agents=[designer_agent], tasks=[designer_task], process="sequential")

    # Step 6: Generate Test Cases (with friendly error handling)
    try:
        test_cases_output = crew_designer.kickoff()
    except Exception as e:
        logging.error("Failed while generating test cases. Likely API quota/LLM error.")
        logging.error(str(e))
        raise SystemExit(1)
    test_cases_text = _to_text(test_cases_output)
    logging.info("Raw test cases output: %s", repr(test_cases_text[:500]))  # Log first 500 chars

    # Parse test cases JSON and enforce count
    test_cases_json = None
    try:
        test_cases_json = json.loads(test_cases_text)
    except Exception as e:
        logging.warning("Direct JSON parsing failed: %s", e)
        logging.info("Attempting to extract JSON from response...")
        test_cases_json = extract_json_from_response(test_cases_text)

    if test_cases_json is None:
        logging.error("Could not parse test cases as JSON. Raw output was: %s", repr(test_cases_text))
        raise SystemExit(1)

    if not isinstance(test_cases_json, list) or len(test_cases_json) < 15:
        logging.error("Test cases must be a JSON array with at least 15 items. Got: %s", type(test_cases_json))
        logging.error("Number of items: %d", len(test_cases_json) if isinstance(test_cases_json, list) else 0)
        raise SystemExit(1)
    
    # Save to cache for future use
    save_test_cases_to_cache(test_cases_json)
# Validate test case coverage
validate_test_case_coverage(test_cases_json, user_story_text)

print("=== Generated Test Cases (JSON) ===")
print(json.dumps(test_cases_json, indent=2))

# Save to JSON
with open("output/test_cases.json", "w", encoding="utf-8") as f:
    json.dump(test_cases_json, f, indent=4, ensure_ascii=False)
    
logging.info("Test cases saved to output/test_cases.json")
logging.info("Total test cases generated: %d", len(test_cases_json))

# Optional: Auto-push to TestRail if configured
if os.getenv("AUTO_PUSH_TESTRAIL", "false").lower() in ("1", "true", "yes"):
    try:
        from integrations.testrail_client import from_env as tr_from_env, TestRailClient

        section_name = os.getenv("TESTRAIL_SECTION_NAME", "Cart - AI Generated (Structured)")
        steps_field_key = os.getenv("TESTRAIL_STEPS_FIELD_KEY")
        expected_field_key = os.getenv("TESTRAIL_EXPECTED_FIELD_KEY")
        scenario_field_key = os.getenv("TESTRAIL_SCENARIO_FIELD_KEY")

        client = tr_from_env()
        section_id = client.ensure_section(section_name)
        created = 0
        for case in test_cases_json:
            title = str(case.get("title") or "(Untitled Case)")
            fields = TestRailClient.map_test_case_to_fields(
                case,
                steps_field_key=steps_field_key,
                expected_field_key=expected_field_key,
                scenario_field_key=scenario_field_key,
            )
            client.add_case(section_id=section_id, title=title, fields=fields)
            created += 1
        print(f"[INFO] Auto-pushed {created} cases to TestRail section '{section_name}'.")
    except SystemExit:
        # propagate configuration failures
        raise
    except Exception as e:
        logging.warning("Auto-push to TestRail failed: %s", e)
