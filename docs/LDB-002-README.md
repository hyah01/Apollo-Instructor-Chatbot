# WELCOME TO LDB-002: Prompt Engineering

In this course, you'll master advanced prompt engineering techniques to create a sophisticated, cost-effective, and user-adaptive AI assistant. You'll transform your basic LLM integration into an intelligent system that understands context, manages resources efficiently, and provides personalized experiences for mission-critical operations.

## Learning Objectives

Your goals are to:
1. Create sophisticated prompts that improve response quality and reduce ambiguity
2. Build comprehensive token tracking and cost management systems
3. Create systems that understand conversation history and user intent
4. Implement user preference detection and dynamic personalization
5. Implement conversation summarization and efficient query processing

## Important Warnings and Guidance

### Implementation Order
- Implement token tracking and cost management first
- Build topic filtering and ambiguity detection systems
- Add query optimization and conversation summarization
- Implement user preference detection and personalization
- Integrate all components into the main LLM service

### Critical Integration Points
- Token tracking must be implemented before modifying existing LLM methods
- Conversation history management is crucial for context-aware features
- User preferences should be stored in session data for persistence
- Background tasks must be properly configured for async operations
- All prompt engineering features should work together seamlessly

### Mission Requirements
- All responses must be relevant to space operations and Apollo missions
- Token usage must be optimized to maintain cost efficiency
- User preferences must be respected and applied consistently
- Conversation context must be preserved while managing length
- System must gracefully handle ambiguous or off-topic queries

### Common Pitfalls

- **Token Counting Accuracy**: Not accounting for conversation history formatting tokens (priming tokens, role labels) will cause inaccurate token counts. Always use the proper method for counting tokens in chat completions, not just raw text.
- **Structured Output Schema**: Forgetting to pass the `structured_schema` parameter to `track_usage` will cause incorrect token estimates. The JSON schema adds tokens to the input that must be counted.
- **Method Name Tracking**: Always provide the `method_name` parameter when calling `use_llm` from other methods (e.g., `valid_topic_by_llm`, `check_ambiguity`, `optimize_query`, `generate_preferences`) to ensure proper organization of token usage data by method. This allows you to track which methods are consuming the most tokens. The `use_llm` method accepts `method_name` as a parameter (default: `"use_llm"`), which is then passed to `track_usage`.
- **Prompt Engineering**: Poorly structured prompts will lead to inconsistent LLM responses. Be explicit, provide examples, and test prompts with various inputs before finalizing.
- **Conversation History Management**: Not properly limiting or summarizing conversation history will cause token costs to grow exponentially. Implement history limiting or summarization early.
- **Topic Validation Context**: Not including conversation history in topic validation will cause false negatives for follow-up questions. Always pass conversation history to validation methods.
- **Ambiguity Detection**: Being too strict in ambiguity detection will frustrate users with unnecessary clarifying questions. Only mark as ambiguous when truly impossible to answer.
- **Query Optimization**: Over-optimizing queries can change the user's intent. Only improve clarity, don't add information the user didn't request.
- **Summarization Timing**: Summarizing too frequently will waste tokens. Only summarize when conversation history exceeds a meaningful threshold (e.g., 10+ messages).
- **User Preference Detection**: Detecting preferences when users haven't indicated any will cause unnecessary preference updates. Only update preferences when there's clear user intent. When calling `use_llm` with preferences, pass them as a dictionary parameter. The `use_llm` method will create a copy of the conversation history and prepend preferences as a system message, ensuring preferences are never saved to conversation history.
- **Background Task Errors**: Not handling exceptions in background tasks (like summarization) will cause silent failures. Always log errors and handle exceptions in async tasks.
- **Session Data Storage**: Using wrong namespaces or not checking for None values will cause errors when retrieving session data. Always use consistent namespaces and handle empty cases.

### Important Note

Before we continue further, ensure that you have set the temperature and model parameters for your OpenAI client in `llm_client.py`.

Go to `llm_client.py` and in the `use_llm` method, set `model = self.model` and `temperature = self.temperature` when making API calls.

**Understanding Model and Temperature:**

- **Model**: The specific LLM version you're using (e.g., `gpt-4o-mini`, `gpt-4`, `gpt-3.5-turbo`). Different models have different capabilities, speeds, and costs. The model determines the base intelligence and knowledge of the AI.

- **Temperature**: A parameter that controls the randomness and creativity of the model's responses. It ranges from 0.0 to 2.0:
  - **Low temperature (0.0-0.3)**: More deterministic, focused, and consistent responses. Best for factual queries, code generation, or when you need precise answers.
  - **Medium temperature (0.4-0.7)**: Balanced creativity and consistency. Good for general conversations and creative tasks.
  - **High temperature (0.8-2.0)**: More creative, diverse, and unpredictable responses. Useful for creative writing, brainstorming, or when you want varied outputs.

For this Apollo Mission Assistant, a temperature around 0.7 provides a good balance between helpfulness and consistency.

Refer to the documents **_Prompt Engineering Best Practices_** and **_Temperature and Token Control_** for more information

## Section LDB-002-1: Implement Logging

<details>
<summary>LDB-002-1</summary>

This section will cover implementing logging utility. The logging utility can be used throughout the application to check your output as you build out this application.

To learn more about the logging system, read the official Python [logging documentation](https://docs.python.org/3/library/logging.html).

### Implementation Steps:

1. **Create Logging Utility:**

    Create a new file in `backend/apollo_mission_assistant/utils` called `logging.py` to contain the logging utility.

    In `utils/logging.py`:
    ```python
    import logging
    import sys
    from typing import Optional

    class CustomFormatter(logging.Formatter):
        """Custom formatter to add colors to log levels."""

        grey = "\x1b[38;20m"
        yellow = "\x1b[33;20m"
        red = "\x1b[31;20m"
        bold_red = "\x1b[31;1m"
        green = "\x1b[32;20m"
        reset = "\x1b[0m"
        template_prefix = "%(asctime)s | %(name)s | %(levelname)s | "
        template_suffix = "%(message)s"

        FORMATS = {
            logging.DEBUG: grey + template_prefix + template_suffix + reset,
            logging.INFO: grey + template_prefix + green + template_suffix + reset,
            logging.WARNING: yellow + template_prefix + template_suffix + reset,
            logging.ERROR: red + template_prefix + template_suffix + reset,
            logging.CRITICAL: bold_red + template_prefix + template_suffix + reset
        }

        def format(self, record):
            log_fmt = self.FORMATS.get(record.levelno)
            formatter = logging.Formatter(log_fmt, datefmt="%Y-%m-%d %H:%M:%S")
            return formatter.format(record)

    def get_logger(
        name: Optional[str] = None,
        level: int = logging.INFO,
    ) -> logging.Logger:
        """
        Create and configure a logger with colored output.

        Args:
            name: Name of the logger
            level: Logging level

        Returns:
            logging.Logger: Configured logger instance
        """
        logger = logging.getLogger(name)
        logger.setLevel(level)

        if not logger.handlers:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(CustomFormatter())
            logger.addHandler(console_handler)
            logger.propagate = False

        return logger
    ```

2. **Add Logging Utility to LLMService and LLMClient:**

    Add logging to the LLM service and client. Use the logger utility to create a logger instance. When instantiating the logger, the `__name__` variable can be used to easily provide the name of the course to the logger.

    In `services/llm_service.py` and `services/llm_client.py`:
    ```python
    # ... existing imports ...
    from apollo_mission_assistant.utils.logging import get_logger

    logger = get_logger(__name__)
    ```

    To use the logger simply call
    ```python
    # ... existing imports ...
    logger.info("Anything you want to log here")
    ```

    You can incorporate logging into any service within your backend by simply importing the logger module and instantiating it. This best practice helps you track important events and errors, making debugging and monitoring much easier.

    After adding logging statements in your service, make some requests to it and check the console output to ensure the logging is functioning as expected.

    This will give you insights into the service's operation and help identify issues that may arise during execution. If you’re not seeing the expected log messages, double-check your logging configuration to confirm that it’s correctly set up to capture and display the logs.

    To include logging during testing to help debug issues, include the `--log-cli-level=INFO -s` flags

</details>

## Section LDB-002-2: Implement Token Usage Tracking

<details>
<summary>LDB-002-2</summary>

Track token usage and costs while maintaining efficient communication.

Refer to the documents **_Prompt Engineering Best Practices_** and **_Temperature and Token Control_** for more information and examples of how to approach this problem.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
   <summary>Steps for Implementing the <code>calculate_cost</code> Method</summary>
   <ol>
       <li>Define the cost per million tokens for input and output:
           <ul>
               <li>Input cost: $0.15 per 1M tokens (as of 2025)</li>
               <li>Output cost: $0.60 per 1M tokens (as of 2025)</li>
           </ul>
       </li>
       <li>Calculate the input cost by multiplying the number of input tokens by the input cost per token:
           <pre><code>input_cost = (input_tokens / 1000000) * 0.15</code></pre>
       </li>
       <li>Calculate the output cost by multiplying the number of output tokens by the output cost per token:
           <pre><code>output_cost = (output_tokens / 1000000) * 0.60</code></pre>
       </li>
       <li>Calculate the total cost by summing the input and output costs:
           <pre><code>total_cost = input_cost + output_cost</code></pre>
       </li>
       <li>Return a dictionary containing the cost information:
           <pre><code>return {
               "input_cost": input_cost,
               "output_cost": output_cost,
               "total_cost": total_cost
           }</code></pre>
       </li>
   </ol>
</details>

<details>
    <summary>Get Usage</summary>
    When implementing the <code>get_usage</code> method, ensure that you handle empty data correctly. If no data exists, return a dictionary with the proper structure where <code>"total"</code> has all fields initialized to 0, and <code>"methods"</code> is an empty dict, i.e.:
    <pre><code>{
    "total": {
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "total_cost": 0.0,
        "average_cost_per_call": 0.0,
        "calls_count": 0
    },
    "methods": {}
}</code></pre>
    <p><strong>Hint:</strong> Use <code>self.session_service.get_session_data(session_id, "token_data")</code> and handle the case where it returns <code>None</code> by returning the default structure above.</p>
</details>

<details>
    <summary>Track Usage - Data Structure Initialization</summary>
    <p>When implementing <code>track_usage</code>, remember that:</p>
    <ul>
        <li><code>get_usage()</code> will always return a valid structure (never None) - either existing data or the default empty structure</li>
        <li>You need to check if a method entry exists before accessing it: <code>if method_name not in usage_data["methods"]:</code></li>
        <li>When initializing a new method entry, set all numeric fields to 0 (or 0.0 for floats) and history to an empty list <code>[]</code></li>
        <li>Always use <code>+=</code> to accumulate values - never use <code>=</code> for totals (except for averages which are calculated)</li>
    </ul>
</details>

<details>
    <summary>Steps for Implementing the <code>track_usage</code> Method</summary>
    <ol>
        <li><strong>Calculate input tokens:</strong>
            <ul>
                <li>Count tokens for each message in conversation_history (including 3 tokens per message for formatting)</li>
                <li>Add 1 token per message if it has a "name" field</li>
                <li>Add 3 priming tokens at the end</li>
                <li>If structured_schema is provided, add tokens for the JSON schema (see code block below)</li>
            </ul>
        </li>
        <li><strong>Calculate response tokens:</strong>
            <ul>
                <li>Use <code>count_tokens</code> to count tokens in the response string</li>
            </ul>
        </li>
        <li><strong>Calculate cost and timestamp:</strong>
            <ul>
                <li>Use <code>calculate_cost</code> to get the cost for this call</li>
                <li>Generate a timestamp using <code>datetime.now().isoformat()</code></li>
            </ul>
        </li>
        <li><strong>Get existing usage data:</strong>
            <ul>
                <li>Call <code>self.get_usage(session_id)</code> to retrieve the current usage structure</li>
                <li>This will return the nested dictionary with "total" and "methods" keys</li>
            </ul>
        </li>
        <li><strong>Update total aggregates:</strong>
            <ul>
                <li>Add current <code>input_tokens</code> to <code>usage_data["total"]["input_tokens"]</code></li>
                <li>Add current <code>response_tokens</code> to <code>usage_data["total"]["output_tokens"]</code></li>
                <li>Add <code>input_tokens + response_tokens</code> to <code>usage_data["total"]["total_tokens"]</code></li>
                <li>Add current <code>cost</code> to <code>usage_data["total"]["total_cost"]</code></li>
                <li>Increment <code>usage_data["total"]["calls_count"]</code> by 1</li>
                <li>Calculate <code>usage_data["total"]["average_cost_per_call"]</code> = total_cost / calls_count</li>
            </ul>
        </li>
        <li><strong>Initialize method entry if needed:</strong>
            <ul>
                <li>Check if <code>method_name</code> exists in <code>usage_data["methods"]</code></li>
                <li>If not, create a new entry with all fields initialized to 0 (or 0.0 for floats) and an empty history list</li>
            </ul>
        </li>
        <li><strong>Update method-specific aggregates:</strong>
            <ul>
                <li>Add current <code>input_tokens</code> to the method's <code>input_tokens</code></li>
                <li>Add current <code>response_tokens</code> to the method's <code>output_tokens</code></li>
                <li>Add <code>input_tokens + response_tokens</code> to the method's <code>total_tokens</code></li>
                <li>Add current <code>cost</code> to the method's <code>total_cost</code></li>
                <li>Increment the method's <code>calls_count</code> by 1</li>
                <li>Calculate the method's <code>average_cost_per_call</code> = method_total_cost / method_calls_count</li>
            </ul>
        </li>
        <li><strong>Append to method history:</strong>
            <ul>
                <li>Append a dictionary with <code>input_tokens</code>, <code>response_tokens</code>, <code>cost</code>, and <code>timestamp</code> to the method's <code>history</code> list</li>
            </ul>
        </li>
        <li><strong>Store and return:</strong>
            <ul>
                <li>Call <code>self.store_usage(session_id, usage_data)</code> to save the updated data</li>
                <li>Return a dictionary with the current call's information: <code>input_tokens</code>, <code>response_tokens</code>, <code>cost</code>, <code>timestamp</code></li>
            </ul>
        </li>
    </ol>
    <p><strong>Key Points:</strong></p>
    <ul>
        <li>Always update BOTH the "total" section AND the method-specific section for each call</li>
        <li>The "total" section aggregates data across ALL methods</li>
        <li>Each method maintains its own separate totals and history</li>
        <li>Use <code>+=</code> to accumulate values (don't overwrite them)</li>
        <li>Remember to initialize method entries before updating them</li>
    </ul>
</details>
</details>

### Implementation Steps:

1. **Add TokenService class to track usage:**

    In `token_service.py`, add the TokenService class, which will be used to track token usage and costs.

    ```python
    import tiktoken
    import json
    from typing import Optional
    from pydantic import BaseModel
    from datetime import datetime
    from apollo_mission_assistant.services.session_service import SessionService

    class TokenService:
        def __init__(self):
            """
            Initialize token tracking system.
            Track total tokens, costs, and usage history per session.
            """
            self.session_service = SessionService()
    ```

2. **Implement count_tokens method in TokenService class:**

    In `token_service.py`, implement the `count_tokens` method, which will be used to count the number of tokens in a string, such as the user's query or the LLM's response.

    Use the `tiktoken` library with the `o200k_base` encoding.

    Refer to this [document](https://cookbook.openai.com/examples/how_to_count_tokens_with_tiktoken) for more information on how to use tiktoken

    ```python
    def count_tokens(self, text: str) -> int:
        """
        Count the number of tokens in a string.

        Args:
            text: The text to count tokens for

        Returns:
            The number of tokens in the text
        """

        # TODO: Implement token counting using tiktoken

        pass
    ```

    When you are ready, run the `set_01` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_01'
    ```

3. **Implement calculate_cost method:**

    In `token_service.py`, implement the `calculate_cost` method, which will be used to calculate the cost of a single API call.

    The current inference cost of the model we're using (gpt-4o-mini) is:
    - Input: $0.15 / 1M tokens
    - Output: $0.60 / 1M tokens

    See the OpenAI pricing page for more information: <https://platform.openai.com/docs/pricing>.

    ```python
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> dict:
        """
        Calculate the cost of a single API call.

        Args:
            input_tokens: Number of tokens in the request
            output_tokens: Number of tokens in the response

        Returns:
            A dictionary containing cost information:
                - input_cost: float
                - output_cost: float
                - total_cost: float
        """

        # TODO: Implement cost calculation

        # Look at the hint if you need help

        pass
    ```

    When you are ready, run the `set_02` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_02'
    ```

4. **Implement store_usage & get_usage methods:**

    In `token_service.py`, implement the `store_usage` method, which will store the usage information for all API calls of a single session.

    Use the SessionService `store_session_data` method to store the token usage and cost in the session. This method requires a namespace to be passed as the second argument, which Redis uses as the key. For this implementation, use the namespace `token_data`.

    **Important:** The data structure stored will be a nested dictionary that organizes token usage by method name. See the structure documented below.

    ```python
    def store_usage(self, session_id: str, usage_data: dict) -> None:
        """
        Store token usage and cost data in the SessionService.

        Args:
            session_id: Unique identifier for the conversation
            usage_data: A dictionary containing the token usage structure:
                {
                    "total": {
                        "input_tokens": int,
                        "output_tokens": int,
                        "total_tokens": int,
                        "total_cost": float,
                        "average_cost_per_call": float,
                        "calls_count": int
                    },
                    "methods": {
                        "method_name": {
                            "input_tokens": int,
                            "output_tokens": int,
                            "total_tokens": int,
                            "total_cost": float,
                            "average_cost_per_call": float,
                            "calls_count": int,
                            "history": [...]
                        },
                        ...
                    }
                }
        """

        # TODO: Implement storing token usage and cost in the SessionService

        pass
    ```

5. **Implement get_usage method:**

    In `token_service.py`, implement the `get_usage` method, which will be used to get the token usage and cost data for a session.

    This method retrieves the stored data structure from SessionService and returns it. The data structure already contains all the aggregated totals and method-specific breakdowns, so this method simply retrieves and returns the stored data.

    **Note:** If the session doesn't exist, return a dictionary with the following structure, where each field in `"total"` is initialized to 0, and `"methods"` is an empty dict, i.e.:

    ```python
    {
        "total": {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "total_cost": 0.0,
            "average_cost_per_call": 0.0,
            "calls_count": 0
        },
        "methods": {}
    }
    ```

    The method should return a nested dictionary structure that provides both overall totals and method-specific breakdowns:

    ```python
    def get_usage(self, session_id: str) -> dict:
        """
        Get token usage and cost data for a session.

        Args:
            session_id: Unique identifier for the conversation

        Returns:
            A dictionary containing token usage and cost data with the following structure:
            {
                "total": {
                    "input_tokens": int,          # Total input tokens across all methods
                    "output_tokens": int,         # Total output tokens across all methods
                    "total_tokens": int,          # Total tokens (input + output) across all methods
                    "total_cost": float,          # Total cost across all methods
                    "average_cost_per_call": float,  # Average cost per call across all methods
                    "calls_count": int            # Total number of API calls across all methods
                },
                "methods": {
                    "method_name": {              # e.g., "use_llm", "ask_llm"
                        "input_tokens": int,      # Total input tokens for this method
                        "output_tokens": int,     # Total output tokens for this method
                        "total_tokens": int,      # Total tokens (input + output) for this method
                        "total_cost": float,      # Total cost for this method
                        "average_cost_per_call": float,  # Average cost per call for this method
                        "calls_count": int,       # Number of calls made by this method
                        "history": [              # List of individual call records for this method
                            {
                                "input_tokens": int,
                                "response_tokens": int,
                                "cost": float,
                                "timestamp": str
                            },
                            ...
                        ]
                    },
                    ...
                }
            }
        """

        # TODO: Implement retrieving token usage and cost from the SessionService
        # Use self.session_service.get_session_data(session_id, "token_data")
        # If no data exists, return: {"total": {...}, "methods": {}}

        pass
    ```

    When you are ready, run the `set_03` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_03'
    ```

6. **Implement track_usage method:**

    In `token_service.py`, implement the `track_usage` method, which will handle updating the session's token usage and costs. It should utilize `store_usage` and `get_usage` (to retrieve existing data before updating it).

    Because each interaction with the `ask_llm` function increases the conversation history, the number of input tokens will also grow with each interaction. When we input the conversation history into the LLM, it doesn't simply encode the text into tokens; there are also priming tokens added in front of each message (such as role labels like "user:" and "assistant:"). As a result, the input will consume additional tokens beyond the initial estimates.

    For a detailed guide on accurately calculating input tokens, refer to the document [Counting tokens for chat completions API calls](https://cookbook.openai.com/examples/how_to_count_tokens_with_tiktoken#6-counting-tokens-for-chat-completions-api-calls)

    **Important:** Each call to `track_usage` must include a `method_name` parameter to identify which method made the API call (e.g., "valid_topic_by_llm") or else it will default to "use_llm". This allows you to track token usage separately for different methods while maintaining overall totals.

    **High-Level Overview:**

    The `track_usage` method maintains a two-level tracking system:
    1. **Total Level**: Aggregates all token usage across ALL methods combined
    2. **Method Level**: Tracks usage separately for each individual method (e.g., "use_llm", "ask_llm")

    For each API call, you need to:
    - Calculate the tokens and cost for this specific call
    - Add these values to BOTH the total aggregates AND the method-specific aggregates
    - Append the call details to the method's history list
    - Store the updated structure and return the current call's information

    **Implementation Strategy:**

    1. **Calculate tokens and cost** for the current API call
    2. **Retrieve existing data** using `get_usage()` - this gives you the current state
    3. **Update total aggregates** - add the current call's values to the totals
    4. **Initialize method entry** if this is the first call from this method
    5. **Update method aggregates** - add the current call's values to the method's totals
    6. **Append to history** - add the call details to the method's history list
    7. **Store and return** - save the updated data and return current call info

    ```python
    def track_usage(self, session_id: str, conversation_history: list[dict], response: str, method_name: str = "use_llm", structured_schema: Optional[BaseModel] = None) -> dict:
        """
        Track token usage for a single API call.

        Args:
            session_id: Unique identifier for the conversation
            conversation_history: The conversation that was sent to the LLM
            response: The response from the LLM
            method_name: Name of the method making the API call (e.g., "use_llm", "ask_llm")
            structured_schema: Optional Pydantic BaseModel used for structured output (adds JSON schema tokens to input)

        Returns:
            A dictionary containing token usage information:
                - input_tokens: int # number of tokens in the input
                - response_tokens: int # number of tokens in the response
                - cost: float # total cost for the single API call
                - timestamp: str # A timestamp of when the call was made
        """

        # TODO: Implement token tracking
        # The data structure should be organized as:
        # {
        #     "total": {
        #         "input_tokens": int,
        #         "output_tokens": int,
        #         "total_tokens": int,
        #         "total_cost": float,
        #         "average_cost_per_call": float,
        #         "calls_count": int
        #     },
        #     "methods": {
        #         "method_name": {
        #             "input_tokens": int,
        #             "output_tokens": int,
        #             "total_tokens": int,
        #             "total_cost": float,
        #             "average_cost_per_call": float,
        #             "calls_count": int,
        #             "history": [
        #                 {
        #                     "input_tokens": int,
        #                     "response_tokens": int,
        #                     "cost": float,
        #                     "timestamp": str
        #                 },
        #                 ...
        #             ]
        #         },
        #         ...
        #     }
        # }

        pass
    ```

    When you are ready, run the `set_04` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_04'
    ```

    After you've passed the set 04 tests, add the following code block to your `track_usage` method. **Place this code right after you finish calculating your input tokens** (before calculating output tokens).

    > **Important Note:** This implementation provides an *estimate* of token usage for structured output schemas. While it will get you very close to the actual token count, there may be small discrepancies. The purpose of this exercise is to help you understand:
    > - How token counting works at a fundamental level
    > - How to estimate costs before making API calls
    > - The mechanics of structured output schema tokenization
    >
    > In production environments, you would typically use the actual token counts returned by the LLM API (`response.usage.input_tokens` and `response.usage.output_tokens`) for accurate tracking. However, understanding manual token counting is valuable for cost estimation and debugging.

    > **Don't worry** if you're not familiar with structured output or Pydantic models yet—we'll cover these concepts in detail in LDB-002-3. For now, just follow the instructions to add this code block.

    ```python
    # Add tokens for JSON schema if structured output is used
    # Place this code AFTER calculating input tokens from conversation_history
    # but BEFORE calculating output tokens
    if structured_schema is not None:
        try:
            # Get JSON schema from Pydantic model
            schema = structured_schema.model_json_schema()

            # Create a compact schema representation matching the API format
            # Extract only essential parts: properties, required, type, title, additionalProperties
            compact_schema = {
                "type": schema.get("type", "object"),
                "properties": schema.get("properties", {}),
                "required": schema.get("required", []),
                "title": schema.get("title", ""),
                "additionalProperties": False
            }

            # Serialize to compact JSON (no spaces) to match API tokenization format
            schema_json = json.dumps(compact_schema, sort_keys=True, separators=(',', ':'))
            schema_tokens = self.count_tokens(schema_json)

            # Add schema tokens to your input token count
            # Replace '[REPLACE ME]' with whatever variable name you're using for input tokens
            [REPLACE ME] += schema_tokens

            logger.info(f"Added {schema_tokens} tokens for structured output JSON schema")
        except Exception as e:
            logger.warning(f"Failed to calculate JSON schema tokens: {e}")

    # Continue with output token calculation and the rest of your code
    ```

7. **Instantiate Token Service in LLMClient:**

    In `llm_client.py`, instantiate the TokenService class in the `__init__` method.

    ```python
    from apollo_mission_assistant.services.token_service import TokenService

    # In __init__:
    self.token_service = TokenService()
    ```

8. **Add TokenService to Dependencies:**

    In `backend/apollo_mission_assistant/core/dependencies.py`:
        - Import TokenService.
        - Create a Singleton Instance.

    ```python
    def get_token_service() -> TokenService:
        # TODO: Implement dependency injection
        pass
    ```

9. **Modify the `use_llm` method in LLMClient to track usage:**

    In `llm_client.py`, modify the `use_llm` method to track token usage and costs.

    The `method_name` parameter is then passed to `track_usage` so you can keep token usage grouped by how each method (such as `use_llm`) is using tokens.

    Since the LLM's response can be either a plain string or a BaseModel instance, make sure to convert it to a string before passing it to `track_usage` to ensure accurate token counting.

    Print out the result of `get_usage` to see the running total token usage and cost or you can check redis.

    ```python
    def use_llm(self, session_id: str, conversation_history: List[Dict[str, str]], method_name: str = "use_llm", structured_schema: Optional[BaseModel] = None) -> str:
        """
        Get a response from the LLM based on the conversation history.

        Args:
            session_id: The unique session identifier
            conversation_history: List of previous messages in the conversation
            method_name: Name of the method making the API call (default: "use_llm")
            structured_schema: Optional Pydantic model for structured output
        Returns:
            The LLM's response text (or BaseModel instance if structured_schema is provided)
        """
        # Track token usage, ensure the response is a string
        self.token_service.track_usage(...)
    ```

    When you are ready, run the `set_05` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_05'
    ```

</details>

## Section LDB-002-3: Apollo Mission and Space Pre-Screening

<details>
<summary>LDB-002-3</summary>

Before we start implementing topic validation, we need to set up **Structured Output** support. This will make future methods that return JSON much easier and less error-prone.

## What is Structured Output?

**Structured Output** is a feature that allows you to define the exact format (schema) you want the LLM to return. Instead of getting free-form text that you then need to parse with `json.loads()` (which can fail if the LLM doesn't format it correctly), structured output guarantees that the response will match your specified schema.

### Benefits:
- **Type Safety**: The response is automatically validated against your schema
- **No Parsing Errors**: You don't need to worry about malformed JSON
- **Better Developer Experience**: Get a Pydantic model object directly instead of parsing strings
- **Consistent Format**: The LLM is constrained to return exactly what you specify

### How it Works:
You define a Pydantic `BaseModel` class that describes the structure you want. The LLM API then ensures the response matches that structure exactly. (More details in further sections!)

**Response Format:** When you use structured output, `responses.parse()` returns a Pydantic model instance (an object of the `BaseModel` class you defined). You can convert this back to a dictionary or JSON string using:
- `response.model_dump()` - Returns a Python dictionary
- `response.model_dump_json()` - Returns a JSON string

This makes it easy to work with the structured data in your code or return it as JSON in API responses.

More information about Structured Outputs can be found [here](https://platform.openai.com/docs/guides/structured-outputs?example=chain-of-thought) and on **_Structured Model Outputs: Getting Predictable Data_** on the guidebook.

## Implementation Steps

### Step 1: Implement Structured Output Logic

Inside `use_llm`, check if `structured_schema` is provided. If it is, use `responses.parse()` instead of `responses.create()`:

(This is an example; you can implement it how you want)

```python
if structured_schema:
    # Use responses.parse() for structured output
    # This method enforces the schema defined in structured_schema
    response = self.client.responses.parse(
        model=self.model,
        input=conversation_history,
        temperature=self.temperature,
        text_format=structured_schema  # Pass the Pydantic model as the schema
    )
    # responses.parse() returns a parsed Pydantic model object
    # Access it via response.output_parsed
    return response.output_parsed
else:
    # Use responses.create() for regular text responses
    response = self.client.responses.create(
        model=self.model,
        input=conversation_history,
        temperature=self.temperature
    )
    # responses.create() returns text content
    return response.output[0].content[0].text
```

**Key Differences:**
- `responses.parse()`: Enforces a schema, returns a parsed Pydantic model object
- `responses.create()`: Returns free-form text that you need to parse manually

### Step 2: Update Token Tracking

**Important:** Don't forget to pass `structured_schema` to your `track_usage` method so it can correctly calculate the additional tokens used by the JSON schema.

This ensures your token estimates are accurate, as structured output schemas add extra tokens to the input.

## Topic Validation with LLM

In this section, you will implement an intelligent topic filtering system that uses the LLM to determine if user queries are relevant to Apollo missions and space exploration. This system will replace simple keyword matching with sophisticated semantic understanding, ensuring that only mission-relevant queries are processed while maintaining context awareness through conversation history.

Ensure it has a solid list of topics to relate to.

Refer to the document **_Prompt Engineering Best Practices_** for more information and examples of how to approach this problem. The response quality is based on how well you prompt engineer the LLM to respond.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
   <summary>Topic Validation Strategy</summary>
   <ol>
       <li>In the prompt define a comprehensive list of acceptable topics related to Apollo missions and space exploration</li>
       <li>Create a clear prompt that instructs the LLM to analyze the query against these topics semantically (focusing on meaning and context) rather than just looking for literal keyword matches</li>
       <li>Include conversation history in the prompt to provide context for queries, and ensure that they are labeled</li>
       <li>Use <code>self.llm_client.use_llm()</code> and pass in a schema (via the <code>structured_schema</code> parameter) to get a structured response containing <code>is_valid</code> and <code>reasoning</code> fields</li>
       <li>Your LLM might work better if you structure the messages as follows:
           <ul>
               <li>Provide the prompt as a system message</li>
               <li>Include conversation history as a separate system message</li>
               <li>Include the user's request as a user message</li>
           </ul>
           Example structure:
           <pre><code>messages = [
                {"role": "system", "content": prompt},
                {"role": "system", "content": f"Conversation history: {history_text}"},
                {"role": "user", "content": f"User's request: {request}"}
            ]</code></pre>
       </li>
   </ol>
</details>

<details>
   <summary>Prompt Engineering Best Practices</summary>
   <ul>
       <li>Be explicit and unambiguous in your instructions to achieve the highest quality responses</li>
       <li>The clearer the prompts are, the better the response will be</li>
       <li>If tests fail, the issue is likely with the prompt's structure rather than the code</li>
       <li>Provide clear examples of what constitutes valid and invalid topics</li>
       <li>Include context from conversation history to help with ambiguous queries</li>
   </ul>
</details>

</details>

### Implementation Steps:

1. **Defining Schema**

    In `types/output_schemas.py` define your first structured output schema

    ```python
    class ValidTopicResponse(BaseModel):
        """
        Describe what kind of schema is this
        """
        is_valid: bool = Field(description="Description Here")
        reasoning: str = Field(description="Description Here")
    ```

2. **Add method to filter topics by LLM:**

    In `llm_service.py`:
    ```python
    from apollo_mission_assistant.types.output_schemas import ValidTopicResponse

    def valid_topic_by_llm(
        self, request: str, conversation_history: list[dict], session_id: str
    ) -> bool:
        """
        Validate if the query is related to Apollo missions and space exploration using the LLM.

        Args:
            request: The user's request text
            conversation_history: List of previous messages in the conversation
            session_id: The unique session identifier for retrieving/storing conversation history

        Returns:
            Whether the request is on-topic and valid
        """

        # TODO: Implement filtering logic using LLM

        # NOTE: The LLM most likely won't know which end of the history is the latest message so clearly indicate that to it.
        # Conversation History is from oldest to newest

        prompt = f"""
        """

        topic_request = [
            {"role": "system", "content": prompt}
        ]

        # Remember to pass in the schema into use_llm using the structured_schema parameter
        # Remember to pass the method_name
        # Call use_llm using self.llm_client.use_llm()

        pass
    ```

   When you are ready, run the `set_06` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_02 and set_06'
   ```

3. **Modify ask_llm to use the new filter:**

   In `llm_service.py`, modify the `ask_llm` method to replace the `valid_topic` method with the new `valid_topic_by_llm` method.

   If `valid_topic_by_llm` returns `True`, then continue with the normal flow. Otherwise, it should return a response that includes "space-related topics" to indicate to the user to stick to space-related topics.

</details>


## Section LDB-002-4: Implement Clarifying Question System

<details>
<summary>LDB-002-4</summary>

In this section, you will implement an intelligent ambiguity detection system that uses the LLM to identify when user queries are unclear or need clarification. This system will generate appropriate clarifying questions to improve response accuracy and user experience, ensuring that Mission Control engineers receive the precise information they need.

Refer to the document **_Prompt Engineering Best Practices_** for more information and examples of how to approach this problem. The response quality is based on how well you prompt engineer the LLM to respond.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
   <summary>Ambiguity Detection Strategy</summary>
   <ol>
       <li><strong>Define the LLM's role:</strong> Instruct the LLM that its job is to analyze requests and conversation history to determine if clarification is needed, and return a clarifying question when ambiguous.</li>
       <li><strong>Create a decision tree structure:</strong> Design a step-by-step decision process that checks:
           <ul>
               <li>Does the request have a clear SUBJECT (what/which thing)?</li>
               <li>Does the request have a clear ACTION (what to do)?</li>
               <li>Can a meaningful answer be provided?</li>
           </ul>
           At each step, consider if conversation history provides missing context.
       </li>
       <li><strong>Establish the golden rule:</strong> Make it clear that "could be more specific" does NOT mean "ambiguous". Only mark as ambiguous if it's IMPOSSIBLE to provide a meaningful answer.</li>
       <li><strong>Define what makes procedural questions non-ambiguous:</strong> Specify that questions like "How do I [action] on [subject]?" are NOT ambiguous if both action and subject are present, even without tools or expertise level specified.</li>
       <li><strong>Set strict criteria for ambiguity:</strong> Only mark as ambiguous if ALL conditions are met: no clear subject, no clear action, impossible to answer, and pronouns/references can't be resolved from history.</li>
       <li><strong>Define what makes questions NOT ambiguous:</strong> List conditions where a question should NOT be marked ambiguous (e.g., clear subject, clear action, answerable with context, etc.).</li>
       <li><strong>Emphasize leniency:</strong> Instruct the LLM to default to NOT ambiguous and only mark ambiguous when absolutely certain the question cannot be answered.</li>
       <li><strong>Add confidence scoring guidelines:</strong> Define what different confidence levels mean (0.0-1.0). You can choose one of two approaches:
           <ul>
               <li><strong>Option 1 - Confidence in determination:</strong> Confidence represents how certain the LLM is about its answer.
                   Example: is_ambiguous=True, confidence=1.0 means "I'm 100% certain this IS ambiguous".
                   Example: is_ambiguous=False, confidence=0.8 means "I'm 80% certain this is NOT ambiguous".</li>
               <li><strong>Option 2 - Gradient scale:</strong> Confidence represents a gradient of ambiguity itself.
                   0.0 = not ambiguous, 1.0 = ambiguous, 0.5 = somewhat ambiguous.
                   In this approach, the confidence score itself indicates the level of ambiguity.</li>
           </ul>
           Define ranges (e.g., 0.0-0.2, 0.8-1.0) and when to use each based on your chosen approach.
       </li>
       <li><strong>Clarify common misconceptions:</strong> Explicitly state what does NOT make a question ambiguous (missing details, lack of expertise level, etc.).</li>
       <li><strong>Provide concrete examples:</strong> Include examples showing both ambiguous and non-ambiguous queries with their confidence scores and reasoning.</li>
        <li>Your LLM might work better if you structure the messages as follows:
           <ul>
               <li>Provide the prompt as a system message</li>
               <li>Include conversation history as a separate system message</li>
               <li>Include the user's request as a user message</li>
           </ul>
           Example structure:
           <pre><code>messages = [
                {"role": "system", "content": prompt},
                {"role": "system", "content": f"Conversation history: {history_text}"},
                {"role": "user", "content": f"User's request: {request}"}
            ]</code></pre>
       </li>
   </ol>
</details>

</details>

### Implementation Steps:

1. **Define Schema**

    In `types/output_schemas.py` define your next schemas and be sure to include descriptions:
    - is_ambiguous: boolean
    - reason_for_ambiguity: explanation of ambiguity evaluation
    - clarifying_question: suggested question to the user to clarify the query
    - confidence: float between 0 (unambiguous) and 1 (ambiguous) or 0 (not confident) and 1 (overly confident) # This is up to how you want it

2. **Create method to detect ambiguity:**

    Create a method to detect ambiguity in user queries. Look for missing context, vague terms, multiple interpretations.
    Ensure that if a clarifying question was asked, and the user answered, that answer shouldn't be marked as ambiguous.

    In `llm_service.py`:

    Import the schema

    ```python
    def check_ambiguity(self, request: str, conversation_history: list[dict], session_id: str) -> dict:
        """
        Check if a request is ambiguous and needs clarification.

        Args:
            request: The user's request text
            conversation_history: List of previous messages in the conversation
            session_id: The unique session identifier for retrieving/storing conversation history

        Returns:
            A dictionary containing ambiguity detection information:
                - is_ambiguous: boolean
                - reason_for_ambiguity: explanation of ambiguity evaluation
                - clarifying_question: suggested question to the user to clarify the query
                - confidence: float between 0 (unambiguous) and 1 (ambiguous)
        """

        # TODO: Instruct the LLM to detect ambiguity in the request

        # NOTE: The LLM most likely won't know which end of the history is the latest message so clearly indicate that to it.
        # Conversation History is from oldest to newest

        prompt = f"""
        """
        ambiguity_request = [
            {
                "role": "system",
                "content": prompt
            }
        ]

        # Pass in the schema using the structured_schema parameter
        # Pass the method_name
        # Call use_llm using self.llm_client.use_llm()

        # This method requires a dict to be returned. If you recall from above, you can convert your BaseModel into a dict by using .model_dump()

        pass
    ```

    When you are ready, run the `set_07` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_07'
    ```

3. **Modify ask_llm to check for ambiguity:**

    In `llm_service.py`, integrate the `check_ambiguity` method into the `ask_llm` method.

    If the query is ambiguous, add the user's query and the clarifying question to the conversation history, then return the clarifying question to the user. Otherwise, if the query is not ambiguous, proceed with the process as normal.

    As the number of operations in the `ask_llm` method increases, such as topic filtering and ambiguity checking, the order of operations should be implemented with care. Consider whether topic filtering should be done before or after ambiguity checking, and how that affects the overall behavior of the assistant.

    As a reminder, the `ask_llm` method should:
    - Get conversation history
    - Check for ambiguity
      - If ambiguous, ask the clarifying question to the user
      - If not ambiguous, proceed with the process as normal
    - Filter off-topic queries

    **⚠️ Important: Error Handling with Try Block**

    Since both `check_ambiguity` and `valid_topic_by_llm` now use LLM API calls, they can potentially throw exceptions (timeouts, connection errors, rate limits, etc.). You must wrap all LLM-related operations in a try-except block to handle these errors gracefully.

    When you are ready, run the `set_08` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_08'
    ```

</details>


## Section LDB-002-5: Implement Query Optimization

<details>
<summary>LDB-002-5</summary>

In this section, you will implement an intelligent query optimization system that uses the LLM to refine and improve user queries before processing them. This system will enhance query clarity, resolve ambiguities, and improve the overall quality of interactions by transforming vague or unclear requests into precise, actionable queries.

Query optimization is crucial as it can clarify ambiguous queries and improve response accuracy. It is recommended to optimize queries before performing other checks, as this can save processing time and improve the overall user experience. For example, a query about the Apollo mission followed by "tell me more about it" can be optimized to "tell me more about the Apollo mission", thus reducing ambiguity and improving context understanding.

Ensure the query optimization doesn't change the essence of the query and also doesn't request specific details if not asked for.

Refer to the document **_Prompt Engineering Best Practices_**

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
   <summary>Query Optimization Strategy</summary>
   <ol>
       <li>Analyze the user's query for potential improvements and clarifications</li>
       <li>Resolve pronouns and references using conversation history context</li>
       <li>Maintain the original intent while improving clarity</li>
       <li>Ensure the optimized query is more clear and less ambiguous</li>
       <li>Consider telling the LLM to only focus on optimizing the prompt and not raise questions when the request is ambiguous</li>
       <li>Ensure the LLM keeps the essence of the query and does not add or subtract anything from it, but only improves clarity (This will save you trouble in future tests)</li>
       <li>Your LLM might work better if you structure the messages as follows:
           <ul>
               <li>Provide the prompt as a system message</li>
               <li>Include conversation history as a separate system message</li>
               <li>Include the user's request as a user message</li>
           </ul>
           Example structure:
           <pre><code>messages = [
                {"role": "system", "content": prompt},
                {"role": "system", "content": f"Conversation history: {history_text}"},
                {"role": "user", "content": f"User's request: {request}"}
            ]</code></pre>
       </li>
   </ol>
</details>

<details>
   <summary>Optimization Examples</summary>
   <ul>
       <li>"Tell me more about it" → "Tell me more about the Apollo 11 mission" (if context is Apollo 11)</li>
       <li>"What about the crew?" → "What about the Apollo 11 crew members?" (if context is Apollo 11)</li>
       <li>"How did they land?" → "How did the Apollo 11 astronauts land on the moon?" (if context is Apollo 11)</li>
   </ul>
</details>

</details>

### Implementation Steps:

1. **Create method to optimize queries:**
    Create a method that optimizes the query that you put in - It essentially will enhance your query and make it clearer and less ambiguous

    In `llm_service.py`:
    ```python
    def optimize_query(self, request: str, conversation_history: list[dict], session_id: str) -> str:
        """
        Optimize a user query for better LLM responses.

        Args:
            request: The user's request text
            conversation_history: List of previous messages in the conversation
            session_id: The unique session identifier for retrieving/storing conversation history

        Returns:
            Optimized version of the query
        """

        # TODO: Create a prompt that instructs the LLM to optimize the query

        # NOTE: The LLM most likely won't know which end of the history is the latest message so clearly indicate that to it.
        # Conversation History is from oldest to newest

        optimize_query_prompt = f"""
        """

        # TODO: Call use_llm using self.llm_client.use_llm() with method_name="optimize_query"
        # TODO: Return the optimized query

        pass
    ```

    When you are ready, run the `set_09` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_09'
    ```

2. **Modify ask_llm to use optimized queries:**

    In `llm_service.py`, modify the `ask_llm` method to use the `optimize_query` method.

    Use the optimized query as a replacement for the original query.

    As a reminder, the `ask_llm` method should:
    - Get conversation history
    - Optimize the query
    - Check for ambiguity
    - Filter off-topic queries

    When you are ready, run the `set_10` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_10'
    ```

</details>

## Section LDB-002-6: Implement Conversation Summarization

<details>
<summary>LDB-002-6</summary>

In this section, you will implement an intelligent conversation summarization system that compresses older parts of the chat history to reduce token usage while preserving important context. This system will help manage long conversations efficiently, reducing costs and improving response times while maintaining the essential information needed for continued interactions.

Refer to the document **_Prompt Engineering Best Practices_**

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
    <summary>Summarize Context Background Steps</summary>
        <ul>
            <li>Retrieve the summary from <code>summarize_context()</code>, but ensure that we aren't passing the whole history as we want to keep a few of the newer messages (how many is up to you)</li>
            <li>Store the latest messages somewhere</li>
            <li>Clear the conversation</li>
            <li>Add the history and keywords</li>
            <li>Add in the latest messages</li>
        </ul>
</details>

</details>

### Implementation Steps:

1. **Define Schema**

    In `types/output_schemas.py` define your next schemas and be sure to include descriptions:
    - summary: The summary of the messages
    - key_points: A list of critical or unresolved points that are important to preserve
    - ...: Any other fields that improve the quality of the summary

2. **Create method to summarize context:**
    Create a method using LLM to summarize messages from the conversation history. The method must preserve important details from the conversation while eliminating unnecessary details.

    The method should be able to handle a large number of messages and should be able to handle messages from different roles; consider how summarizing system, assistant, and user messages might be handled differently.

    In addition to the summary, the method should also return a list of important details or key points. For example, if the user is problem-solving, a key detail would be the initial problem and the current progress. Feel free to include extra fields, in addition to the summary and key points, if they improve the quality of the summary.

    In `llm_service.py`:

    Import Schemas

    ```python
    async def summarize_context(self, conversation_history: list[dict], session_id: str) -> dict:
        """
        Asynchronously summarize a list of messages while preserving important details.

        Args:
            conversation_history: List of messages from the conversation

        Returns:
            A dictionary containing summarization details:
                - summary: The summary of the messages
                - key_points: A list of critical or unresolved points that are important to preserve
                - ...: Any other fields that improve the quality of the summary
        """

        # TODO: Create a prompt that instructs the LLM to summarize the messages and provide schema
        # TODO: Call use_llm using self.llm_client.use_llm() with method_name="summarize_context" and structured_schema
        # TODO: Return the dictionary

        pass
    ```

    When you are ready, run the `set_11` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_11'
    ```

3. **Create method to summarize context asynchronously:**

    Create a method that can be called in the background to allow `summarize_context` to be performed asynchronously. This method will call `summarize_context` and take care of clearing history and adding the summary details to the new history.

    Summarize only the older messages, leaving a selection of the most recent messages to maintain more precise context for the conversation. How many messages to leave is up to your discretion, but at minimum the last assistant and user messages should be preserved.

    Keep in mind that the summarization process occurs asynchronously, so the conversation history may have changed by the time the summary is generated.

    In `llm_service.py`:
    ```python
    async def summarize_context_background(self, conversation_history: list[dict], session_id: str):
        """
        Asynchronously summarize conversation history while preserving important details.
        This function runs in the background.

        Args:
            conversation_history: List of previous messages in the conversation
            session_id: The unique session identifier for retrieving/storing conversation history
        """

        # TODO: Implement

        # If stuck look at hint

        pass
    ```

    When you are ready, run the `set_12` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_12'
    ```

4. **Modify mission_support.py to manage context asynchronously:**

    In `mission_support.py`, modify the `process_mission_request` method to use the `summarize_context_background` method, and include the `BackgroundTasks` parameter.

    When the user makes a request, the `process_mission_request` method should check if the conversation summarization process is needed, and if so, trigger the `summarize_context_background` method to summarize the conversation history asynchronously. Unnecessary summarization should be avoided to save on token usage.

    You can remove the limit conversation functionality from `ask_llm`, since we will be using this from now on.

    First, you would want to import `BackgroundTasks` from `fastapi`

    In `async def process_mission_request(...)`:
    ```python
    @router.post("/request", response_model=MissionSupportResponse)
    async def process_mission_request(
        request: MissionSupportRequest,
        req: Request,
        background_tasks: BackgroundTasks, # TODO: Add this to your parameters
        llm_service: LLMService = Depends(get_llm_service),
    ):
        """
        Handles a user request by communicating with the LLM service.

        This endpoint processes the input request and generates a response using the language model.
        It maintains conversational context by storing at least the last five messages from the session.
        """
        session_id = req.state.session_id

        # TODO: Determine whether to trigger background summarization based on what condition?
        # Consider:
        # - If the length of the conversation history is too long (e.g., more than 10-15 messages)?
        # - If the current input token count is too large (e.g., approaching token limits)?
        # - Or both conditions?

        llm_response = ... # Leave the same as before
    ```

    The `summarize_context_background` can be added to the `background_tasks` parameter with the `conversation_history` and the `session_id` as the first and second arguments, respectively, if the condition is met for background summarization. For example:
    ```python
    background_tasks.add_task(llm_service.summarize_context_background, conversation_history, session_id)
    ```

    When you are ready, run the `set_13` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_13'
    ```

</details>

## Section LDB-002-7: Implement User Preference Detection and Dynamic Personalization

<details>
<summary>LDB-002-7</summary>

In this section, you will implement an intelligent user preference detection system that analyzes user requests to determine their interaction preferences. These preferences are stored separately in session storage and dynamically applied to LLM calls, ensuring personalized experiences that adapt to individual user needs without cluttering conversation history. This approach improves satisfaction and communication effectiveness for Mission Control engineers while maintaining clean, manageable conversation data.

The system will analyze various aspects of user interaction style, including the level of detail in questions and response length preferences. Prior preferences should be considered when analyzing current requests, allowing for gradual preference refinement over time.

Refer to the document **_Prompt Engineering Best Practices_** for more information and examples of how to approach this problem.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently. There are many different ways you can complete this course, but here is one way you can complete it.

<details>
   <summary>Generate Preference Strategy</summary>
   <ol>
       <li>Ensure the LLM analyzes queries semantically to understand preference</li>
       <li>Only return preferences when there's a clear indication from the user:
           <ul>
               <li>Example: "I want to know more about something" indicates desire for more detailed information</li>
               <li>Example: "Can you explain that in simpler terms?" indicates preference for less technical language</li>
               <li>Example: "Give me a brief summary" indicates preference for shorter responses</li>
           </ul>
       </li>
       <li>Maintain preference as None unless there's clear user intent to change</li>
       <li>Ensure that the LLM only returns preferences when clearly indicated by the user. Provide examples to help it understand how to process correctly:
            <ul>
                <li>"I want more details" indicates only `technical_level` should be changed</li>
                <li>"I want a short response" indicates only `response_length` should be changed</li>
            </ul>
       </li>
   </ol>
</details>

<details>
   <summary>Apply Preferences Strategy</summary>
   <ol>
       <li><strong>Important:</strong> User preferences should NOT be stored in conversation history. This prevents issues with conversation summarization and duplicate system messages.</li>
       <li>Preferences are stored separately in session storage using the `user_preferences` namespace.</li>
       <li>When calling `use_llm`, pass preferences as a dictionary parameter. The `use_llm` method will dynamically prepend them as a system message to the conversation history.</li>
       <li>This ensures preferences are always current and never get summarized or duplicated in the conversation history.</li>
       <li>The preference system message should be formatted clearly, indicating it's the user's preference (e.g., "User Preference: ...").</li>
   </ol>
</details>

<details>
   <summary>Handle User Preference Strategy</summary>
   <ol>
       <li>Retrieve the Current Preference</li>
       <li>Generate New Preference</li>
       <li>Check if there are any changes</li>
       <li>If so apply the changes</li>
       <li>Ensure anything that is an empty string from the new preference is set to the current preference value, because there were no changes in that preference field</li>
       <li>Set preference in session storage (preferences will be applied dynamically in use_llm)</li>
   </ol>
</details>

</details>

### Implementation Steps:

1. **Define Schema**

    In `types/output_schemas.py` define your next schemas and be sure to include descriptions:
    - technical_level: The technical terminology usage (simple, normal, advanced)
    - response_length: The response length preferences (short, medium, long)
    - Any other

2. **Create method to generate preferences:**

    Create a method that analyzes a request to generate user preferences.

    User preferences should include the following fields:
    - technical_level: The technical terminology usage (simple, normal, advanced)
    - response_length: The response length preferences (short, medium, long)

    If the user's request does not clearly indicate a preference, then return an empty string for each field, such as:
    ```json
    {
        "technical_level": "",
        "response_length": ""
    }
    ```

    In `llm_service.py`:

    Import Schema

    ```python
    def generate_preferences(self, session_id: str, request: str) -> dict:
        """
        Analyze user's interaction style and generate user preferences.

        Args:
            session_id: The unique session identifier for retrieving/storing conversation history
            request: The user's request text

        Returns:
            A dictionary containing user preferences:
                - technical_level: The technical terminology usage (simple, normal, advanced)
                - response_length: The response length preferences (short, medium, long)
                - Any other
        """

        # TODO: Implement style analysis to generate user preferences and pass in the schema using the structured_schema parameter
        # TODO: Call use_llm using self.llm_client.use_llm() with method_name="generate_preferences" and structured_schema
        # TODO: Return the dictionary

        pass
    ```

    When you are ready, run the `set_14` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_14'
    ```

3. **Create methods to save and retrieve preferences:**

    User preferences should be saved to the session storage. Use the `user_preferences` namespace for preferences.

    If there's no preference stored, when using `get_preferences`, ensure it returns the preferences as default.

    In `llm_service.py`:
    ```python
    def set_preferences(self, session_id: str, preferences: dict):
        """
        Set user preferences in session storage.

        Args:
            session_id: Unique identifier for the conversation
            preferences: Dictionary containing user preferences
        """

        # TODO: Implement user preference saving

        pass
    ```

    ```python
    def get_preferences(self, session_id: str) -> dict:

        """
        Retrieve user preferences from session storage.

        Args:
            session_id: Unique identifier for the conversation

        Returns:
            A dictionary containing user preferences:
                - technical_level: The technical terminology usage
                - response_length: The response length preferences
        """

        # TODO: Implement user preference retrieval

        pass
    ```

4. **Modify use_llm to apply preferences dynamically:**

    Modify `use_llm` to dynamically prepend a system message with user preferences when making LLM calls. User preferences should be applied for user-facing responses but not for internal LLM calls (like topic validation or ambiguity detection).

    Modify the `use_llm` method in `llm_client.py` to:
    1. Add a parameter `preferences` (default `None`) to control when preferences should be applied:
        ```python
        def use_llm(self, session_id: str, conversation_history: List[Dict[str, str]], method_name: str = "use_llm", structured_schema: Optional[BaseModel] = None, preferences: dict = None) -> str:
        ```
    2. If preferences exist, create a system message with the preferences
    3. Create a **copy** of the conversation history (do not modify the original)
    4. Prepend the preference system message to the copy before calling the LLM API
    5. Format the preference message clearly (e.g., "User Preference: technical_level=advanced, response_length=long")

    **Critical:** The modified conversation history (with preferences prepended) should only be used for the LLM API call - do NOT save it back to conversation history.

    **DO NOT modify the original `conversation_history` parameter directly!** If you modify the original list, the preferences will be saved back to the conversation history, causing the exact problems we're trying to avoid (preferences getting summarized, duplicated, etc.). Always create a copy of the list before modifying it.

    In `llm_service.py`, modify the `ask_llm` method to use the argument `preferences=self.get_preferences(session_id)` when calling `self.llm_client.use_llm()` for the final user-facing response.

    When you are ready, run the `set_15` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_15'
    ```

5. **Create method to handle preferences:**

    Create a method that will handle updating the user preferences. Only update preferences if the user's request indicates a change of preferences, such as requesting a longer response.

    This method should:
    1. Retrieve current preferences using `get_preferences`
    2. Generate new preferences from the request using `generate_preferences`
    3. Check if there are any changes
    4. If changes exist, merge them with current preferences (only update fields that changed)
    5. Save the updated preferences using `set_preferences`

    In `llm_service.py`:
    ```python
    def handle_user_preferences(self, session_id: str, request: str):
        """
        Handle updating user preferences based on the user's request.

        Only updates preferences if the request indicates a change. Preferences are stored
        in session storage and will be automatically applied in use_llm.

        Args:
            session_id: Unique identifier for the conversation
            request: The user's request text
        """

        # TODO: Implement updating user preference

        pass
    ```

    When you are ready, run the `set_16` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_16'
    ```

6. **Modify ask_llm to integrate user preferences:**

    In `llm_service.py`, modify the `ask_llm` method to integrate user preferences. It should call the `handle_user_preferences` method to update the user preferences based on the request.

    When you are ready, run the `set_17` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_02 and set_17'
    ```


</details>

## Testing

To ensure functionality and reliability, you must verify your code passes all LDB-002 tests. For the sake of proper testing, please do NOT modify the tests for the current course. You are free to add additional tests if you see necessary. Upon getting approval to move on to course 3 by an instructor, you are free to modify these tests to test for regressions as some tests may no longer work upon course 3 changes.

Use the checklist below to ensure you have covered all requirements:

- [ ] All unit tests in Course 2 (`course_02`) pass successfully
- [ ] All manual tests in Course 2 pass successfully

### Running Tests

To run all tests for the course:
```bash
docker exec bootcamp-backend pytest -m 'course_02'
```

To run tests for specific sections:
```bash
docker exec bootcamp-backend pytest -m 'course_02 and set_01'
docker exec bootcamp-backend pytest -m 'course_02 and set_02'
# ... and so on
```

To run individual tests by name:
```bash
docker exec bootcamp-backend pytest -k 'test_ambiguous_query_detection'
```

To include logging during testing to help debug issues, include the `--log-cli-level=INFO -s` flags:
```sh
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -k 'Test Name here'
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -m 'course_02 and set_01'
```

If you want more information or if some tests fail and it doesn't fully tell you what's wrong, then use `-vv` instead of `-v`:
```bash
docker exec bootcamp-backend pytest -vv -m 'course_02 and set_01'
```

## Expected Outcomes

- All unit tests should pass without errors
- Integration tests should confirm that services communicate correctly and handle data as expected
- Token tracking should accurately count and calculate costs
- Topic filtering should correctly identify relevant and irrelevant queries
- Ambiguity detection should generate appropriate clarifying questions
- Query optimization should improve query clarity and context
- Conversation summarization should preserve important context while reducing token usage
- User preference detection should dynamically apply preferences to LLM calls appropriately

## Troubleshooting

If you encounter any issues while running tests:

- **Check the console output for error messages**: Look for specific error messages that indicate what went wrong
- **Verify prompt engineering**: Most issues in this course are prompt-related. Test your prompts with various inputs and iterate based on results
- **Check API keys**: Ensure that your OpenAI API key is correctly set in the `.env` file
- **Verify session data**: Ensure that session data is being stored and retrieved correctly from Redis
- **Check background tasks**: Verify that background tasks are properly configured for async operations
- **Review token counting**: If token counts seem incorrect, verify that you're counting tokens correctly, including conversation history formatting
- **Check structured output**: If structured output isn't working, verify that you're using `responses.parse()` with the correct schema
- **Verify conversation history**: Ensure that conversation history is being properly maintained and limited as expected

**Common Error Messages:**
- `AuthenticationError` or `Invalid API Key`: Check your `.env` file and ensure the API key is correct
- `RateLimitError`: You've hit OpenAI's rate limit. Notify the instructors.
- `TokenLimitExceeded`: Your conversation history is too long. Verify that history limiting or summarization is working
- `JSONDecodeError`: Structured output response isn't valid JSON. Check your prompt and schema definition. Or Response is not a valid JSON.
- `AttributeError` or `KeyError`: Missing required fields in response. Verify your schema matches the LLM output
- `ConnectionError`: Unable to connect to OpenAI API. Check your internet connection and API endpoint

### Error Handling Best Practices

When implementing error handling throughout this course, follow these guidelines:

1. **Always wrap API calls in try-except blocks**: OpenAI API calls can fail for various reasons (network issues, rate limits, etc.)
2. **Provide specific error messages**: Instead of generic "An error occurred", provide context about what failed
3. **Log errors appropriately**: Use your logger to record errors with sufficient detail for debugging
4. **Handle different exception types**: Different OpenAI exceptions require different handling:
   - `AuthenticationError`: Invalid API key - return user-friendly message
   - `RateLimitError`: Rate limit exceeded - suggest waiting or implement backoff
   - `APIConnectionError`: Network issues - suggest retrying
   - `APIError`: General API error - log details and return generic message
5. **Don't break the conversation flow**: Errors in one feature (e.g., token tracking) shouldn't prevent the main conversation from continuing
6. **Return appropriate fallbacks**: When validation or processing fails, return helpful messages that guide users

By following these guidelines, you can ensure that your implementation is robust, reliable, and ready for deployment in Mission Control operations.

<br/><br/>
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission