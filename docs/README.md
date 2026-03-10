# Apollo Mission Assistant

Hi, [Student Name]!

An AI-powered assistant for Apollo space missions, providing information and support for mission operations.

## Overview

The Apollo Mission Assistant is designed to provide information and assistance related to space missions, leveraging AI to respond to user queries and maintain conversation context across sessions.

## Features

- AI-powered responses to mission-related queries
- Session management for maintaining conversation context
- RESTful API endpoints for mission support
- Redis-based session storage
- Modern React frontend with TypeScript
- Auto-generated API client from OpenAPI specification
- React Query for data fetching and caching
- React Router for navigation

## Project Structure

```
apollo-mission-assistant/
├── backend/               # FastAPI backend implementation
│   ├── apollo_mission_assistant/
│   │   ├── api/
│   │   │   └── api_v1/
│   │   │       ├── api.py
│   │   │       └── endpoints/  # API endpoint handlers
│   │   ├── core/          # Core configuration and dependencies
│   │   ├── data/          # Data storage (ChromaDB, PDFs, configs)
│   │   ├── middleware/    # Request/response middleware
│   │   ├── services/      # Business logic services
│   │   ├── types/         # Type definitions and schemas
│   │   ├── utils/         # Utility functions (OCR, PDF parsing)
│   │   └── validators/    # Input validation logic
│   ├── config/            # Configuration files
│   ├── tests/             # Test suite
│   ├── requirements.txt   # Python dependencies
│   ├── pytest.ini         # Pytest configuration
│   └── Dockerfile
├── docs/                 # Documentation files
│   ├── LDB-002-README.md
│   ├── LDB-003-README.md
│   ├── LDB-004-README.md
│   ├── LDB-005-README.md
│   └── LDB-006-README.md
├── frontend/             # React frontend implementation
│   ├── src/
│   │   ├── api/          # API client and service functions
│   │   ├── components/   # Reusable React components
│   │   ├── hooks/        # Custom React hooks
│   │   └── App.tsx       # Main application component
│   ├── Dockerfile
│   ├── package.json
├── README.md
└── docker-compose.yml
```

## Backend Components

### Core Services

- **LLMService**: Handles interactions with the language model
- **LLMClient**: Provides the core LLM communication functionality
- **SessionService**: Manages user sessions and conversation history

### API Endpoints

- `/api/v1/support/request`: Main endpoint for mission support queries
- `/api/v1/support/session-example/*`: Example endpoints demonstrating session management
- `/api/v1/version`: Version information

## Learning Objectives for LDB-001
- How to initialize and use the OpenAI API
- How to manage conversation history with Redis
- How to implement topic filtering for user requests
- How to handle API errors gracefully

## Section LDB-001-1: Installation & Setup

1. **Install prerequisites**

- git
  - <https://git-scm.com/downloads>
- Docker
  - <https://www.docker.com/get-started/>

2. **Fork the repository**

- Navigate to the repository page on GitHub: <https://github.com/TechEmpower-Bootcamps/AI-Developer-Bootcamp>
- Click the "Fork" button in the top right corner

3. **Clone your forked repository**

- Navigate to your forked repository on GitHub
- Click the "Code" button and copy the URL
- Open a terminal and run:
  ```sh
  git clone <your-forked-repository-url>
  ```
- Navigate to the project root directory and verify that you have a `backend` and `frontend` directories, and a `docker-compose.yml` file.

4. **Run the application**

- Run the docker compose file:

   ```sh
   docker compose up --build
   ```

   This will start the backend and frontend services. Once the services are running, you should see a message similar to this:

   ```sh
   bootcamp-frontend  | > apollo-mission-assistant-frontend@0.0.1 dev
   bootcamp-frontend  | > vite --host
   bootcamp-frontend  |
   bootcamp-frontend  |
   bootcamp-frontend  |   VITE v6.2.2  ready in 257 ms
   bootcamp-frontend  |
   bootcamp-frontend  |   ➜  Local:   http://localhost:5173/
   bootcamp-frontend  |   ➜  Network: http://172.18.0.4:5173/
   ```

   All services should now be running and the application is ready to use.

   **If you see an error message resembling this:**

   ```console
   ERROR: Head "https://ghcr.io/v2/techempower-bootcamps/ai-developer-bootcamp/fcas-app/manifests/latest": unauthorized
   ```

   Please contact your bootcamp instructor.

- To verify that the backend is running, navigate to the backend URL: <http://localhost:8111/docs>

   You should see the backend's Swagger UI and API documentation.

   An alternative ReDoc API documentation is available at: <http://localhost:8111/redoc>

- To verify that the frontend application is running, navigate to the frontend URL: <http://localhost:5173/>

   You should see the Apollo Mission Assistant application.

- You can stop the application by pressing `Ctrl+C` in the terminal.

5. **Add configurations**

   > **⚠️ Important**: This step is required for the application to work correctly. Many students miss this step, which causes configuration errors later.

   **Create a copy of the `settings.toml` file** in the `backend/config` directory and name it `settings.development.toml`. This file will contain the configuration for the development environment.

   ```sh
   # From the root directory
   cp backend/config/settings.toml backend/config/settings.development.toml
   ```

- You can view the new `settings.development.toml` file and see the default values. For now, it will contain a few basic configurations for the LLM. Later in the course, more configurations will be added here.

6. **Add Environment Configuration**
- Create a copy of the `.env.example` in the `backend` directory. This file will contain any sensitive configuration variables, such as API keys.

   ```sh
   # From the root directory
   cp backend/.env.example backend/.env
   ```

- Open the new `.env` file and fill in the empty fields. Any changes to this file will not take effect until the application's Docker container is restarted.

## Section LDB-001-2: Development Tools & Debugging

### Redis

Redis is used to store session data, such as the conversation history. To inspect or modify the Redis data, navigate to the RedisInsight URL: <http://localhost:5540/>

You should see your local Redis instance listed under _redis:6379_. After submitting a query through either the frontend or Swagger UI, you can inspect the data here.

### API Usage - Debugging

The easiest way to interact with the backend is to use the Swagger UI at <http://localhost:8111/docs>
This is an interactive website that allows you to use all the endpoints.

**Note:** Initially, before implementing the LLM service, the application will respond to all queries with a placeholder message. Once you implement the LLM service (see Section LDB-001-3), it will use the actual LLM responses.

### Session Management

The application uses Redis to maintain session state. Each user gets a unique session ID stored in a cookie.

Example session endpoints:

```
POST /api/v1/support/session-example/store
{
  "value": "test data"
}

GET /api/v1/support/session-example/retrieve
```

## Section LDB-001-3: Implement the LLMService and LLMClient classes

### LLMService and LLMClient Implementation

In this exercise, you'll learn how to integrate a large language model (LLM) into a real-world FastAPI application. Your goal is to implement a working LLM-powered assistant that can respond to questions about Apollo missions and space exploration. Each of the "STEPS" in the `llm_client.py` and `llm_service.py` corresponds to a section in the README below.

The `use_llm` method for communicating with the OpenAI API is located in the `LLMClient` class (`backend/apollo_mission_assistant/services/llm_client.py`). This separation allows the LLM communication logic to be reused across different services without circular dependencies. You'll need to:

1. Initialize `LLMClient` in `LLMService.__init__`
2. Implement the `use_llm` method in `LLMClient`
3. Use `self.llm_client.use_llm()` in your `ask_llm` method

1. **Initialize LLMClient and communicate with OpenAI's API**

   First, in `llm_service.py`, initialize the `LLMClient` in the `__init__` method:
   ```python
   from apollo_mission_assistant.services.llm_client import LLMClient

   # In __init__:
   self.llm_client = LLMClient(config)
   ```

   Then, in `llm_client.py`, implement the `use_llm` method. This method will be used to communicate with the OpenAI API.

   See the OpenAI documentation for how to send a request to the LLM: <https://platform.openai.com/docs/api-reference/responses>

   - To extract just the text portion from the response, use:
      ```sh
      response.output[0].content[0].text
      ```

   **HINT:** You'll need to set the API key in `.env`. If you don't have a key, ask your bootcamp admin.

   **Note:** The easiest way to interact with the backend is to use the Swagger UI at <http://localhost:8111/docs>. This is an interactive website that allows you to use all the endpoints.

   Initially, before implementing this method, the application will respond to all queries with the response from `llm_service.get_sample_response()`. After implementing `use_llm`, it will use the actual LLM responses.

   **Troubleshooting:** If you get an internal error, consider restarting the Docker container for the change to take effect.

   When you're ready, run the `set_01` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_01 and set_01'
   ```

2. **Filter off-topic requests**
   Implement the `valid_topic` method. This method will be used to filter requests that are not related to Apollo missions and space exploration.

   Check the request to determine if the query is valid by looking for mission-related keywords. The method should return `True` if the query is on-topic, and `False` if it's off-topic.

   Consider keywords like: "apollo", "moon", "nasa", "rocket", "astronaut", "lunar", "commander", "mission", etc.

   **Note:** We will dive deeper into using OpenAI for topic validation in future courses.

   When you're ready, run the `set_02` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_01 and set_02'
   ```

3. **Append the user's request to the conversation history**
   In the `ask_llm` method, implement the behavior to append the user's request to the conversation history. Use the `session_service.add_message` method to add the message to the conversation history. Make sure to choose the correct role for the message

   `user`: For user questions or inputs.
   `assistant`: For LLM responses from the assistant.
   `system`: For system-level prompts or background context.

   Off-topic requests should not be added to the conversation history.

   When you're ready, run the `set_03` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_01 and set_03'
   ```

4. **Send the conversation to the LLM**
   In the `ask_llm` method, implement the behavior to send the conversation to the LLM. Use `self.llm_client.use_llm()` to send the conversation to the LLM.

   - Use the `get_conversation_history()` method in `session_service` to get the conversation history.
   - Call `self.llm_client.use_llm(session_id, conversation_history)` to get the LLM response.
   - Use the response from `use_llm` as the response to the user, replacing the placeholder response.

   When you're ready, run the `set_04` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_01 and set_04'
   ```

5. **Add the LLM's response to the conversation history**
   In the `ask_llm` method, add the LLM's response from `self.llm_client.use_llm()` to the conversation history. Use the `session_service.add_message` method with the appropriate role.

   When you're ready, run the `set_05` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_01 and set_05'
   ```

6. **Limit the conversation history**
   In the `ask_llm` method, limit the conversation history to the last 5 turns. A "turn" consists of one user request and one assistant response pair, so 5 turns means 5 user messages and 5 assistant responses.

   When you're ready, run the `set_06` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_01 and set_06'
   ```

7. **Handle potential errors**
   In the `ask_llm` method, implement the behavior to handle errors gracefully.

   Read this [document](https://platform.openai.com/docs/guides/error-codes#api-errors) for more information on exceptions.

   Error categories to handle should include:
   - API timeouts and connection issues
   - Rate limiting and backoff
   - Token limit exceeded
   - Invalid API key
   - Unexpected API responses

   Print the error message to the console, and return an error message as the response to the user.

   When you're ready, run the `set_07` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_01 and set_07'
   ```

## Section LDB-001-4: Integrate with the frontend

In the `backend/apollo_mission_assistant/api/api_v1/endpoints/mission_support.py` file, replace the call to `get_sample_response` with a call to the `ask_llm` method to use the actual LLM implementation instead of the placeholder response.

## Intellisense

Because the project runs in a container, your IDE's intellisense may not work as expected. To enable intellisense, you can install the project's dependencies outside of the container.

### Backend Intellisense

This will require a compatible version of Python installed, 3.11 or higher.

Navigate to the backend directory and create a virtual environment and install the dependencies.
```sh
# Starting in the root directory
cd backend
python -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

If your IDE is having trouble using the Python interpreter from the virtual environment, you may need to open the `backend` directory itself in your IDE.

### Frontend Intellisense

This will require a compatible version of Node.js installed, version 23 or higher.

Navigate to the frontend directory and install the dependencies.
```sh
# Starting in the root directory
cd frontend

# If using npm
npm install

# If using yarn
yarn install
```

## Tests

To run the test suite for a course, use Docker to execute the pytest command. Make sure that the docker services are up before running the tests. For the sake of proper testing, please do NOT modify the tests for the current course. You are free to add additional tests if you see necessary. Upon getting approval to move on to course 2 by an instructor, you are free to modify these tests to test for regressions as some tests may no longer work upon course 2 changes.

You can run all tests for an entire course, such as course 1:
```sh
docker exec bootcamp-backend pytest -m 'course_01'
```

You can also run all tests for a specific step within a course, such as test set 3 (for step 3) of course 1:
```sh
docker exec bootcamp-backend pytest -m 'course_01 and set_03'
```

Individual tests can be run by name, such as `test_use_llm_implementation`, by replacing the `-m` flag (marker) with the `-k` flag (keyword):
```sh
docker exec bootcamp-backend pytest -k 'test_use_llm_implementation'
```

<br/><br/>
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission