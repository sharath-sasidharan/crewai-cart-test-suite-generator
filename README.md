## 🎯 Project Overview

This project automates test case generation using two AI agents that collaborate to transform e-commerce user stories into comprehensive test suites:

- 🔍 **Requirements Analyst**: Extracts and analyzes testable requirements, including edge cases and boundary conditions
- 🧪 **Test Case Designer**: Generates detailed test cases covering positive, negative, and boundary scenarios

## 📤 Outputs

- 📄 **Structured Test Cases**: `output/test_cases.json` (JSON format)
- 🚀 **TestRail Integration**: Automated push to test management system
- 🔌 **API Testing**: Postman collection for automated API testing (`output/test_cases.postman_collection.json`)

## ⚙️ Prerequisites

- 🐍 **Python 3.9+**
- 📦 **Node.js 18+** (for API testing)
- 🔑 **Environment Setup**:
  - Create `.env` file with: `OPENAI_API_KEY=your_openai_key`
  - (Optional) TestRail configuration (see below)
- 📚 **Install Dependencies**:
  ```bash
  venv\Scripts\python.exe -m pip install -r requirements.txt
  ```

## 🚀 Quick Start

### 1️⃣ Prepare Your User Story
- 📝 Default path: `data/user_story.txt`
- 🔧 Or set `USER_STORY_PATH` to a `.txt`, `.md`, or `.json` file

### 🔄 Consistent Test Generation
- **Caching**: Test cases are automatically cached based on user story content
- **Consistency**: Same user story generates identical test cases across runs
- **Force Regeneration**: Set `FORCE_REGENERATE=true` to regenerate test cases

### 2️⃣ Generate Test Cases
```bash
venv\Scripts\python.exe main.py
```

**What happens:**
- 🔍 Requirements Analyst extracts ≥8 testable requirements
- 🧪 Test Case Designer generates ≥15 comprehensive test cases
- 💾 Results saved to `output/test_cases.json`
- ✅ Automatic schema validation ensures quality
- 🚀 (Optional) Auto-push to TestRail if configured

## 🤖 How the Agents Work

### 🔍 Requirements Analyst
- 📖 Parses user story and acceptance criteria
- 🎯 Identifies functional requirements and edge cases
- ⚠️ Flags unclear or missing requirements

### 🧪 Test Case Designer
- ✅ Generates positive test scenarios
- ❌ Creates negative test scenarios  
- 🔄 Designs boundary value test cases
- 📋 Includes detailed steps, test data, and expected results

## 🚀 TestRail Integration (Optional)

### 📝 Configuration
Add to your `.env` file:
```bash
TESTRAIL_BASE_URL=https://yourcompany.testrail.io
TESTRAIL_USERNAME=you@company.com
TESTRAIL_API_KEY=your_api_key_or_password
TESTRAIL_PROJECT_ID=1
```

### 🔄 Usage
**Manual Push:**
```bash
venv\Scripts\python.exe scripts\push_to_testrail.py --section-name "Cart - AI Generated (Structured)"
```

**Auto-Push:** Set `AUTO_PUSH_TESTRAIL=true` in `.env` and run `main.py`

## 🔌 API Testing (Optional)

### 🎯 Generate Postman Collection
```bash
npm run generate:postman
```

### 📥 Import & Configure
1. **Import** `output/test_cases.postman_collection.json` into Postman
2. **Set Environment Variables**:
   - `baseUrl` (e.g., `http://localhost:8000`)
   - `authToken` (if authentication required)

### ✨ Features
- 🏷️ **Grouped by Scenario**: Positive, Negative, Boundary test cases
- 🧪 **Built-in Assertions**: Automatic status and response validation
- 🔄 **Smart Routing**: Automatic method/path inference from test titles
- 🚀 **Ready to Run**: Import and execute immediately

---

## 📊 What's Covered

- ✅ **Requirements**: ≥8 extracted testable requirements
- 🧪 **Test Cases**: ≥15 comprehensive scenarios (positive/negative/boundary)
- 📄 **Output**: Machine-readable JSON format
- 🔌 **API Testing**: Ready-to-use Postman collection with assertions

