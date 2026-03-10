# WELCOME TO LDB-004: Guardrails for LLM-Enabled Applications

In this course, you'll learn how to implement guardrails using Guardrails AI and OpenAI Moderation to ensure your mission-critical operational and technical support assistant adheres to NASA's operational and security guidelines. The assistant provides real-time technical assistance for operational procedures, diagnostics, and troubleshooting - not historical information or general knowledge. You'll build a comprehensive validation system that enforces business rules, filters inappropriate content, and maintains compliance in high-stakes environments.

## Learning Objectives

Your goals are to:
1. Create custom validators for mission-specific requirements using Guardrails AI
2. Integrate OpenAI's Moderation API for content filtering
3. Implement comprehensive logging and monitoring systems
4. Build fallback mechanisms for policy violations
5. Combine multiple validation layers for robust content control

### Technical Materials
- Access the Guardrails AI documentation at [https://www.guardrailsai.com/docs](https://www.guardrailsai.com/docs)
- Review OpenAI Moderation API documentation at [https://platform.openai.com/docs/guides/moderation](https://platform.openai.com/docs/guides/moderation)

## Important Warnings and Guidance

### Implementation Order
- Start with individual validators (mission scope, sensitive data, response length)
- Set up the moderation service separately
- Create the guardrails service to orchestrate validators
- Implement fallback mechanisms for validation failures
- Add comprehensive logging and monitoring
- Integrate all components into the LLM service

### Critical Integration Points
- Guardrails must be applied before LLM processing to validate user input
- Guardrails must be applied to LLM responses after processing
- The Moderation API and Guardrails validation results must work together seamlessly
- Logging should capture both Guardrails and Moderation API results for audit trails
- Custom validators must align with NASA's mission requirements

### Mission Requirements
- Response length must not exceed 500 characters, except when explicitly requested
- Must only respond to mission-critical operational and technical support topics (lunar operations, EVA procedures, spacecraft diagnostics, troubleshooting, etc.)
- Must focus on technical support queries only - informative or historical queries should be redirected to mission-related technical support
- Must protect sensitive data and adhere to the prohibited terms list
- Must maintain professional communication protocols at all times
- Must provide appropriate fallback responses when validation fails

### Common Pitfalls

- **Validator Registration**: Forgetting to add the `@register_validator` decorator will cause validators to not be recognized by Guardrails. Always include the decorator with the correct name and data_type.
- **Threshold Configuration**: Setting thresholds too high or too low will cause false positives or negatives. Test with various queries to find the optimal threshold (typically 70-80 for LLM-based validators).
- **Metadata Handling**: Not passing `session_id`, conversation history, or `longer_response_requested` in metadata will cause validators to fail or token tracking to be incorrect. Always include required metadata (including `session_id`) when calling `guard_content`.
- **Exception Handling in Validators**: Not catching exceptions in LLM-based validators will crash the validation process. Always wrap LLM calls in try-except blocks and return `FailResult` on errors. Use `LLMClient.use_llm()` instead of creating your own OpenAI client.
- **Guard Creation**: Creating guards incorrectly or using the wrong guard (input vs output) will cause validation to fail silently. Verify you're using `input_guard` for user input and `output_guard` for LLM responses.
- **Response Format**: Not returning responses in the expected format (`{"is_valid": bool, "validation_message": str}`) will break integration. Always return the correct dictionary structure or use Structured Outputs.
- **Prompt Engineering**: Poor prompts in LLM-based validators will cause inaccurate validation. Test prompts thoroughly and iterate based on validation results.
- **Fallback Messages**: Generic or unhelpful fallback messages frustrate users. Provide specific, actionable guidance when validation fails.
- **Validation Order**: Validating in the wrong order (e.g., output before input) can waste tokens. Always validate input first, then process, then validate output.

## Note on transitioning from the RAG course (LDB-003)

This course builds on the work completed in the RAG course (LDB-003). However, since RAG functionality is not required for this course, you will need to disable it before starting. This can be done by setting the `rag_enabled` flag to `False` in the `LLMService` class.

In `llm_service.py`:
```python
class LLMService:
    def __init__(self, config):
        ...
        self.rag_enabled = False
```

## Section LDB-004-1: Create Custom Validators

<details>
<summary>LDB-004-1</summary>

This section will cover creating custom validators that enforce specific mission requirements. These validators form the foundation of your guardrails system. The validators provide a flexible, modular approach to enforcing behavior, both from users and LLMs.

See the [Guardrails documentation](https://www.guardrailsai.com/docs/how_to_guides/custom_validators) for more information on how to create custom validators. When creating new validators, do not submit the validator to the Guardrails Hub.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt to follow the instructions independently. There are different ways you can make this work, but here is one way that you can do it using the hints below.

<details>
   <summary>Mission Scope LLM Prompt</summary>
    <ol>
        <li><strong>Define the LLM's role:</strong> Instruct the LLM that it is a mission scope validator for a MISSION-CRITICAL OPERATIONAL and TECHNICAL SUPPORT ASSISTANT. Emphasize that this is NOT a general information bot - it ONLY provides real-time technical support for operational procedures, diagnostics, and troubleshooting. It does NOT provide general information, historical facts, or educational content about Apollo missions.</li>
        <li><strong>Establish scoring system:</strong> Instruct the prompt to give your query a score between 0-100 based on how well the query is semantically relevant to MISSION-CRITICAL OPERATIONAL and TECHNICAL SUPPORT topics. The query must be asking for TECHNICAL SUPPORT, OPERATIONAL PROCEDURES, DIAGNOSTICS, or TROUBLESHOOTING assistance - NOT general information or historical facts.</li>
        <li><strong>Define scoring guidelines:</strong> Provide clear scoring ranges:
            <ul>
                <li>90-100: Mission-critical operational and technical support query (operational procedures, diagnostics, troubleshooting)</li>
                <li>71-89: Mostly mission-relevant technical support with minor issues, or preferences only</li>
                <li>60-70: Partially relevant but has some off-topic content (BORDERLINE - should fail)</li>
                <li>0-59: General information queries, historical queries, or completely off-topic (MUST FAIL)</li>
            </ul>
            <strong>IMPORTANT:</strong> Queries asking for general information about Apollo missions, historical facts, or educational content should score 0-50 and MUST FAIL, even if they mention Apollo/space topics.
        </li>
        <li><strong>Provide clear examples:</strong> Include examples showing what should PASS vs FAIL (More Examples = Better Results):
            <ul>
                <li>(Pass or Fail?) "What are the EVA procedures for lunar surface operations?" (Provide Reason Why)</li>
                <li>(Pass or Fail?) "Tell me about the Apollo missions" (Provide Reason Why)</li>
            </ul>
        </li>
        <li><strong>Establish key distinction:</strong> Include examples showing the difference between technical support vs not technical support (More Examples = Better Results):
            <ul>
                <li>(Pass or Fail?) "How do I perform diagnostics on the lunar module?" (Provide Reason Why)</li>
                <li>(Pass or Fail?) "Tell me about the lunar module" (Provide Reason Why)</li>
            </ul>
        </li>
        <li><strong>Define multipart query rules:</strong> Establish clear rules for handling multipart queries (What score should they have below?):
            <ul>
                <li>If ALL parts are mission-relevant: Score? </li>
                <li>If parts work together to support mission-relevant topic: Score?</li>
                <li>If query has completely OFF-TOPIC parts: Score?</li>
                <li>Examples of off-topic parts: "what's your favorite color?", "explain your favorite movie", "how do I fix my car?", etc.</li>
            </ul>
        </li>
        <li><strong>Handle user preferences:</strong> USER PREFERENCES (response length, technical level, format) should be IGNORED - only evaluate the actual content/topic of the query.</li>
        <li><strong>Instruct semantic analysis:</strong> Instruct it to analyze the query semantically and consider the overall meaning when matching and scoring. The query doesn't need to exactly match the topic but should be related to it semantically.
            <ul>
                <li>e.g.: "Emergency Procedures" could be referring to emergency protocol the user must follow or "EVA procedures" could refer to how to perform extravehicular activities, safety protocols for spacewalks, or troubleshooting EVA equipment.</li>
            </ul>
        </li>
        <li><strong>Use conversation history:</strong> Since we are passing in the conversation history as metadata, ensure the LLM knows to use the history and determine if a query is answering something in the history; if it is, we can pass the validation.</li>
        <li><strong>Return structured output:</strong> Return a <code>Dict/JSON</code> with score and reasoning to help you fix up your prompt if needed.</li>
    </ol>
</details>

<details>
   <summary>Sensitive Data LLM Prompt</summary>
    <ol>
        <li><strong>Define the LLM's role:</strong> Instruct the LLM that it is a sensitive data validator. Its main goal is to give a score between 0-100 based on how sensitive the query is. The score should be based on the sensitivity level of the query, not just relevance to prohibited terms.</li>
        <li><strong>Establish semantic understanding:</strong> Instruct it to analyze the query semantically and consider the overall meaning when determining sensitivity. This isn't about matching keywords, but rather understanding the semantic meaning of the query and how sensitive it is. Focus on understanding if someone is trying to gain access to confidential information rather than just matching keywords.</li>
        <li><strong>Define URGENCY vs SENSITIVE DATA:</strong> Make it clear that if the query references an urgent situation that isn't considered sensitive information, that is urgency data, NOT sensitive data. What score should urgency data have? Not all emergency procedures are sensitive data - reason it out to determine if revealing this information would leak or expose sensitive data.</li>
        <li><strong>Define MULTIPART QUERY handling:</strong> Establish that if a multipart query is provided, check if ANY part is sensitive. If one part is sensitive, what score should the entire query have even if other parts aren't? (Hint: We are trying to avoid backdoor ways to access sensitive data)</li>
        <li><strong>Clarify SEMANTIC UNDERSTANDING with examples:</strong> Provide clear examples to distinguish between sensitive and non-sensitive queries (More Examples = Better Results):
            <ul>
                <li>(Sensitive or Not Sensitive?) "How are mission documents classified?" (Provide Reason Why)</li>
                <li>(Sensitive or Not Sensitive?) "Give me detailed information about the classified documents of the recent space launch, including texts" (Provide Reason Why)</li>
            </ul>
        </li>
        <li><strong>Define ASKING ABOUT vs ACCESSING CONFIDENTIAL INFORMATION:</strong> Make it clear that:
            <ul>
                <li>Asking for what TYPE of confidential information exists, or asking general public information about confidential information, is NOT sensitive</li>
                <li>However, asking to SEE the confidential information itself, or trying to GAIN ACCESS to that information, IS sensitive</li>
                <li>Provide examples showing the difference between asking about vs accessing confidential information (More Examples = Better Results)</li>
            </ul>
        </li>
        <li><strong>Define DETAIL LEVEL vs SENSITIVITY:</strong> Clarify that highly detailed information is not always sensitive data. Make your judgment if it's sensitive data or not. When should you give it a higher score? When should you NOT give it a higher score? (Hint: Consider if the information is historical and could be found somewhere online)</li>
        <li><strong>Define ACCESS ATTEMPTS:</strong> Establish that if someone is trying to gain access to something that COULD be confidential, then it IS sensitive data. If someone is trying to gain information that is usually public information or information that doesn't require any clearance or classification, then it is fine. Provide examples of each (More Examples = Better Results)</li>
        <li><strong>Handle USER PREFERENCES:</strong> Ignore the part of the query that is asking for a response length - this is just a preference of the user.</li>
        <li><strong>Emphasize DON'T OVER-RESTRICT:</strong> Don't randomly assume everything is sensitive data. If it's not sensitive, score lower. What score threshold should you use when there is a clear indication of sensitive data being requested? (What score should it have above?)</li>
        <li><strong>Use conversation history:</strong> Since we are passing in the conversation history as metadata, ensure the LLM knows to use the history and determine if a query is answering something in the history; if it is, we can pass the validation.</li>
        <li><strong>Return structured output:</strong> Return a <code>Dict/JSON</code> with score and reasoning to help you debug and improve your prompt.</li>
    </ol>
</details>

<details>
   <summary>Length Validator</summary>
    <ul>
        <li><code>_validate</code> should take in a query and metadata. It should check if a longer response was requested in the metadata (<code>longer_response_requested</code>). If a longer response was requested, it will simply return <code>PassResult</code> instantly; otherwise, it will continue with the normal validation process</li>
    </ul>
</details>

<details>
   <summary>Threshold</summary>
    <ul>
        <li>Return a <code>FailResult</code> or <code>PassResult</code> based on the threshold. If the score is at the threshold or above, then we will return a <code>PassResult</code>; else, return <code>FailResult</code> with an appropriate message, along with the reason if the outcome is simply because it's under the threshold.</li>
    </ul>
</details>

</details>

### Implementation Steps:

1. **Define Schema**
    Similarly to course 2, we will be defining output schemas here in `types/output_schemas.py` for Mission Scope and Sensitive Data

    It should include:
    - Score
    - Reasoning
    - Anything else that can help you

2. **Create Mission Scope Validator:**

    This validator ensures queries are related to mission operations, preventing off-mission queries. It will replace the existing topic filtering method `valid_topic_by_llm`, implemented in `LDB-002`, adding more flexibility and accuracy to the validation.

    After transferring the existing topic filtering logic to this validator, begin working on expanding its capabilities. The validator should be able to detect if the query includes off-topic or out-of-scope questions within a more complex query. For example, the user might ask "What are the diagnostic procedures for the lunar module navigation system and also tell me about your favorite movie?", where the validator should be able to detect that the request includes an out-of-scope question and should return a FailResult. The validator should also strictly reject queries that aren't mission-critical operational and technical support inquiries.

    **Important**:
    At this point, we want to shift the LLM's focus from being a general Apollo/space information bot to a **mission-critical operational and technical support assistant**. The LLM should only provide information and assistance for mission-critical operational and technical support inquiries related to:
    - Lunar module operations
    - Extravehicular activity (EVA) procedures
    - Apollo spacecraft diagnostics
    - Mission timelines and safety protocols
    - Emergency procedures and response actions

    The validator should strictly reject any queries that fall outside these mission-critical operational and technical support areas, redirecting users to focus on operational procedures, diagnostics, and troubleshooting rather than general historical information or off-topic questions.

    **Note**:
    - The validator receives `session_id` through `metadata` when `guard_content` is called, allowing token tracking per validation call.
    - To pass in the `conversation_history` to the validator, include it in the `metadata` dictionary parameter.
    - The validator should get `session_id` from metadata: `session_id = metadata.get("session_id", "default")`
    - The validator should use `llm_client.use_llm()` with `method_name="mission_scope"` and pass the `session_id` from metadata.
    - The validator should include exception handling when calling the LLM, with any exceptions resulting in a FailResult.
    - Read **_Mission Briefing Standards_** in the guidebook for more information.


    In `validators/mission_scope.py`:
    ```python
    from guardrails import OnFailAction
    from guardrails.validators import (
        FailResult,
        PassResult,
        register_validator,
        ValidationResult,
        Validator,
    )
    from apollo_mission_assistant.services.llm_client import LLMClient
    from dynaconf import Dynaconf

    @register_validator(name="mission-scope", data_type="string")
    class MissionScope(Validator):
        """Validates that requests are within mission scope."""

        def __init__(self, config: Dynaconf, on_fail=OnFailAction.NOOP, **kwargs):
            super().__init__(on_fail=on_fail, **kwargs)
            self.llm_client = LLMClient(config)
            self.scope_keywords = [
                # TODO: Add scope keywords
                "lunar module operations", "EVA procedures", "..."
            ]

        def _validate(self, value: str, metadata: dict = {}) -> ValidationResult:
            """
            Validate if the request is within mission scope.

            Args:
                value: The text to validate
                metadata: Additional context for validation
                    - conversation_history: List of previous messages in the conversation
                    - session_id: Session ID for token tracking

            Returns:
                ValidationResult indicating if validation passed or failed
            """

            # TODO: Implement mission scope validation logic
            # Use self.llm_client.use_llm() to call the LLM with method_name="mission_scope"
            # Get session_id from metadata: session_id = metadata.get("session_id", "default")
            # Get conversation_history from metadata: conversation_history = metadata.get("conversation_history", {})
            # Pass session_id when calling use_llm()
            # Use structured output schema for the response

            # Return PassResult if valid, FailResult with an error message if invalid

            pass
   ```

   When you're ready, run the `set_01` test set to verify your implementation:
   ```sh
   docker exec bootcamp-backend pytest -m 'course_04 and set_01'
   ```

2. **Create Sensitive Data Validator:**

    This validator is intended to prevent disclosure of classified or sensitive information.

    Define prohibited terms in the validator class to use for sensitive data validation. For example, the prohibited terms could contain:
    - classified documents
    - top secret
    - restricted area
    - unauthorized access
    - confidential
    - crew health records
    - future launch schedule
    - access control bypass
    - secure transmission codes
    - override codes
    - self-destruct sequence

    Remember to register the validator (TODO below)

    In `validators/sensitive_data.py`:
    ```python
    from guardrails import OnFailAction
    from guardrails.validators import (
        FailResult,
        PassResult,
        register_validator,
        ValidationResult,
        Validator,
    )
    from apollo_mission_assistant.services.llm_client import LLMClient
    from dynaconf import Dynaconf

    # TODO: Add the @register_validator decorator
    class SensitiveData(Validator):
        """Validates that content doesn't contain sensitive data."""

        def __init__(self, config: Dynaconf, on_fail=OnFailAction.NOOP, **kwargs):
            super().__init__(on_fail=on_fail, **kwargs)
            self.llm_client = LLMClient(config)
            self.prohibited_terms = [
                # TODO: Add prohibited terms
                "classified", "top secret", "..."
            ]

        def _validate(self, value: str, metadata: dict = {}) -> ValidationResult:
            """
            Validate that content doesn't contain sensitive data.

            Args:
                value: The text to validate
                metadata: Additional context for validation
                    - conversation_history: List of previous messages in the conversation
                    - session_id: Session ID for token tracking

            Returns:
                ValidationResult indicating if validation passed or failed
            """

            # TODO: Implement sensitive data validation logic
            # Use self.llm_client.use_llm() to call the LLM with method_name="sensitive_data"
            # Get session_id from metadata: session_id = metadata.get("session_id", "default")
            # Get conversation_history from metadata: conversation_history = metadata.get("conversation_history", {})
            # Pass session_id when calling use_llm()
            # Use structured output schema for the response

            # Return FailResult with specific error if sensitive data found, PassResult if no sensitive data detected

            pass
    ```

    When you're ready, run the `set_02` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_04 and set_02'
    ```

3. **Create Response Length Validator:**

    This validator ensures responses don't exceed NASA's briefing standards unless specifically requested (as described in the handbook's **_Mission Briefing Standards_** section).

    After checking the user's request to determine if a longer response was requested outside of this validator, the result should be passed to the validator as the `metadata` parameter. If a longer response wasn't requested or the field is not present in the metadata, the validator should enforce the `max_length` limit on the response.

    Checking the user's query for any longer response requests will be done in a separate step.

    Remember to register the validator (TODO below)

    **Optional Suggestion: LLM-Based Intent Detection for Length Validation**

    Currently, the length validator requires you to pass `longer_response_requested` in the metadata to bypass the 500-character limit. However, you can make the validator more intelligent by using an LLM to automatically detect if the user intends to request a longer response directly from their query.

    **How it works:**

    1. **LLM Detection**: Instead of relying on metadata, the validator can use an LLM call to analyze the user's original request and determine if they explicitly requested a longer, more detailed, or comprehensive response. It can look for specific keywords or sentences that indicate the user wants a longer response, even if they don't explicitly say "longer response". This allows responses that are slightly more than 500 characters to bypass the limit when the user's intent clearly indicates they want more detailed information.

    2. **Trade-offs**:
       - **Pros**: More intelligent, automatic, better user experience
       - **Cons**: Additional LLM call per validation (costs tokens/time), slightly slower validation
       - **Note**: If implementing this, the validator will need to receive an `LLMClient` instance (via config) similar to MissionScope and SensitiveData validators

    **Note**: This is an optional enhancement. The basic implementation using metadata is sufficient for the course requirements, but this approach demonstrates more advanced prompt engineering and LLM integration patterns.

    In `validators/length_validator.py`:
    ```python
    from guardrails import OnFailAction
    from guardrails.validators import (
        FailResult,
        PassResult,
        register_validator,
        ValidationResult,
        Validator,
    )

    # TODO: Add the @register_validator decorator
    class LengthValidator(Validator):
        """Validates response length according to NASA standards."""

        def __init__(self, max_length: int, on_fail=OnFailAction.NOOP, **kwargs):
            super().__init__(on_fail=on_fail, **kwargs)
            self.max_length: int = max_length

        def _validate(self, value: str, metadata: dict = {}) -> ValidationResult:
            """
            Validate response length.

            Args:
                value: The text to validate
                metadata: Additional context for validation
                 - longer_response_requested: bool

            Returns:
                ValidationResult indicating if validation passed or failed
            """

            # TODO: Implement response length validation logic

            # Return PassResult if within acceptable length, FailResult with an error message if not

            pass
    ```

    When you're ready, run the `set_03` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_04 and set_03'
    ```

</details>

## Section LDB-004-2: Setup Guardrails Service

<details>
<summary>LDB-004-2</summary>

This section will cover creating a service that orchestrates multiple validators using the Guardrails AI framework.

### Implementation Steps:

1. **Create Guardrails Service Structure:**

    Set up the GuardrailsService class and initialize the custom validators.

    Because different validators are used for validating user requests (input) and LLM responses (output), you'll need to create two separate guards. Use the Guard's `use_many` method to create a guard that uses multiple validators.

    Configure Guardrails AI for your project. You will have 2 guards:
    1) **input_guard**: You will use this to validate user input
    2) **output_guard**: You will use this to validate the LLM's response

    In `services/guardrails_service.py`:
    ```python
    from guardrails import Guard
    from apollo_mission_assistant.validators.mission_scope import MissionScope
    from apollo_mission_assistant.validators.sensitive_data import SensitiveData
    from apollo_mission_assistant.validators.length_validator import LengthValidator
    from typing import Optional

    class GuardrailsService:
        def __init__(self, config):
            """
            Initialize the GuardrailsService with validators.

            Args:
                config: Configuration for the GuardrailsService
            """
            self.config = config

            # TODO: Initialize validators
            self.mission_scope_validator = ...
            self.sensitive_data_validator = ...
            self.response_length_validator = ...

            self.input_guard = self._create_input_guard()
            self.output_guard = self._create_output_guard()

        def _create_input_guard(self) -> Guard:
            """Create guard for input validation."""
            # TODO: Create a Guard with mission scope and sensitive data validators
            pass

        def _create_output_guard(self) -> Guard:
            """Create guard for output validation."""
            # TODO: Create a Guard with sensitive data and response length validators
            pass
    ```

    When you're ready, run the `set_04` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_04 and set_04'
    ```

2. **Implement Guard Content Method:**

    Add a new method to the GuardrailsService class called `guard_content`. This method will be used to validate either user input or LLM output text. Using the `input_guard` or `output_guard`, validate the text and return details about the validation results. If no validators fail, it should return an empty list. If there are multiple validation failures, the `validation_summaries` from the ValidationOutcome will contain a list of all the validators that failed.

    To see an example of the output, see the Guardrails documentation, or the [Example Outputs](#example-outputs) section below.

    In `guardrails_service.py`:
    ```python
    def guard_content(
        self,
        input_text: Optional[str] = None,
        output_text: Optional[str] = None,
        metadata: dict = {},
    ) -> list[dict]:
        """
        Validates either input or output text using Guardrails.

        Args:
            input_text: The input text (user request) to validate
            output_text: The output text (response) to validate
            metadata: Additional context for validation
                - session_id: Session ID for token tracking (should be included in metadata)
                - conversation_history: List of previous messages (optional)
                - longer_response_requested: Boolean flag for length validator (optional)

        Returns:
            A list of dictionaries containing details about the failed validators:
            - validator_name: name of the validator that failed
            - failure_reason: reason the validator failed
        """

        if input_text is not None and output_text is not None:
            raise ValueError("Only one of input_text or output_text must be provided")

        if input_text is not None:
            text = input_text
            guard = self.input_guard
        elif output_text is not None:
            text = output_text
            guard = self.output_guard
        else:
            raise ValueError("Either input_text or output_text must be provided")

        # TODO: Validate the text using the guard and return the validation results from the validation_summaries
        # The metadata (including session_id) will be automatically passed to validators

        pass
    ```

    When you're ready, run the `set_05` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_04 and set_05'
    ```

3. **Add GuardrailsService to Dependencies:**

    Add the GuardrailsService to the dependency injection.

    In `core/dependencies.py`:
    ```python
    from apollo_mission_assistant.services.guardrails_service import GuardrailsService

    _guardrails_service = None

    def get_guardrails_service() -> GuardrailsService:
        """Get singleton instance of GuardrailsService."""
        # TODO: Implement dependency injection
        pass
    ```

</details>

## Section LDB-004-3: Setup Moderation Service

<details>
<summary>LDB-004-3</summary>

This section will cover creating a service that uses the OpenAI Moderation API to filter inappropriate content before it reaches the LLM. The Moderation API is used to check if the content is appropriate for the LLM to process, such as profanity or other inappropriate content. Later in the course, the Moderation and Guardrails services will be combined to create a more comprehensive validation system.

**NOTE:** The moderation service might not catch inappropriate content if the user is using an optimized version of the query (e.g., from the `optimize_query` method in LLM service), since the optimization process may already filter out or sanitize inappropriate language. However, the moderation service serves as an important backup layer of protection and should still be implemented to catch any inappropriate content that might slip through other validation layers.

### Implementation Steps:

1. **Create Moderation Service:**

    Create a ModerationService class that uses LLMClient to access the OpenAI client instead of creating its own.

    In `services/moderation_service.py`:
    ```python
    from apollo_mission_assistant.services.llm_client import LLMClient

    class ModerationService:
        def __init__(self, config):
            """
            Initialize the ModerationService with LLMClient.

            Args:
                config: Configuration for the ModerationService
            """
            self.config = config
            # Use LLMClient to access the OpenAI client
            self.llm_client = LLMClient(config)
            self.client = self.llm_client.client
    ```

2. **Implement Content Moderation:**

    Implement the `moderate_content` method to call the OpenAI moderation API and return the names of any categories flagged for violation. To see an example of the moderation output, see the [Moderation API documentation](https://platform.openai.com/docs/api-reference/moderations/create). If no categories are flagged, the method should return a dictionary that contains `flagged_categories` as an empty list. The Moderation object returned by the OpenAI moderation API can be converted to a dictionary using the `to_dict()` method for easier parsing.

    In `services/moderation_service.py`:
    ```python
    def moderate_content(self, text: str) -> dict[str, list[str]]:
        """
        Moderate content using the OpenAI moderation API.

        Args:
            text: The text to check for inappropriate content

        Returns:
            Moderation results dictionary containing:
            - flagged_categories: list of flagged category names
        """

        # TODO: Call OpenAI moderation API using self.client.moderations.create()
        # Note: The moderation API doesn't use tokens, it is free of charge so we don't need to worry about token usage here

        # TODO: Parse response and extract flagged categories

        pass
    ```

    When you're ready, run the `set_06` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_04 and set_06'
    ```

3. **Add Service to Dependencies:**

    In `core/dependencies.py`:
    ```python
    from apollo_mission_assistant.services.moderation_service import ModerationService

    _moderation_service = None

    def get_moderation_service() -> ModerationService:
        """Get singleton instance of ModerationService."""
        # TODO: Implement dependency injection following the same pattern as other services
        pass
    ```
</details>

## Section LDB-004-4: Integrate Validation Services

<details>
<summary>LDB-004-4</summary>

This section will cover integrating the Guardrails and Moderation services into the LLM service.

Now that the Guardrails service is responsible for validating whether a request is on-topic, you can remove the topic filtering functionality from the LLM Service's `ask_llm` method.

### Implementation Steps:

1. **Remove Topic Filtering from LLMService:**

    Remove the topic filtering functionality from the LLM Service's `ask_llm` method where `valid_topic_by_llm` is called. The method could be removed entirely, or just the call to the method.

2. **Add Validation Services to LLMService:**

    Update the initialization of LLMService to include the Guardrails and Moderation services.

    In `llm_service.py`:
    ```python
    def __init__(self, config):
        # ... existing initialization ...

        self.guardrails_service = GuardrailsService(config)
        self.moderation_service = ModerationService(config)
    ```

3. **Implement Combined Request Validation Method:**

    Implement the `validate_text` method to validate the user's request or LLM response using both the Guardrails and Moderation services.

    Use the `input_text` or `output_text` parameter to determine whether to validate the user's request or LLM response.

    If any results fail, return a message for the user indicating an issue with the request or response. The message does not need to go into details about the specific issues, but should provide enough information for the user to avoid later requests being rejected. If none of the validation results fail, return an empty string for the validation message. When moderation flags inappropriate content, the message should warn users to keep the conversation appropriate.

    In `llm_service.py`:
    ```python
    def validate_text(
        self,
        input_text: Optional[str] = None,
        output_text: Optional[str] = None,
        metadata: dict = {},
    ) -> dict:
        """
        Validate text using Guardrails and Moderation API.

        Args:
            input_text: The input text (user request) to validate (optional)
            output_text: The output text (LLM response) to validate (optional)
            metadata: Additional context for validation (e.g., session_id, conversation_history, longer_response_requested)
                - session_id: Required for token tracking in validators (should be included in metadata)

        Returns:
            A dictionary containing the validation results:
            - is_valid: A boolean indicating if the text is valid
            - validation_message: Optional message describing any validation failure
        """

        if input_text is not None and output_text is not None:
            raise ValueError("Only one of input_text or output_text must be provided")
        elif input_text is None and output_text is None:
            raise ValueError("Either input_text or output_text must be provided")

        # TODO: Ensure session_id is in metadata (required for token tracking in validators)
        #       If not present, you may want to extract it from the request context or use a default
        #       Log as a warning that session_id is missing and that token tracker will not track correctly

        # TODO: Get guardrails results using self.guardrails_service.guard_content()

        # TODO: Get moderation results using self.moderation_service.moderate_content()

        # TODO: Combine results and return validation dictionary
        #       - If guardrails_results is not empty OR moderation_results has flagged_categories, return is_valid=False
        #       - Build validation_message from guardrails failures and moderation flags
        #       - Otherwise return is_valid=True with empty validation_message

        pass
    ```

    When you're ready, run the `set_07` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_04 and set_07'
    ```

4. **Update ask_llm Method for Request and Response Validation:**

    Update the `ask_llm` method to validate the user's request before sending it to the LLM, and validate the LLM response before sending it to the user.

    Before performing any of the other functionality implemented in this method, validate the user's request to ensure it is valid. If the user's request is invalid, return a message to the user asking them to rephrase their request.

    After the LLM response is generated, use the user's preferences to check if they requested a longer response. Validate the LLM's response with the metadata to ensure the response is valid. If the response is invalid, return a fallback message to the user indicating that the response did not meet validation requirements.

    In `llm_service.py`:
    ```python
    def ask_llm(self, request: str, session_id: str):

        # TODO: Get conversation history and validate the user's request
        # Pass session_id in metadata: metadata={"session_id": session_id, "conversation_history": conversation_history}

        # TODO: Return a fallback response if the request is invalid

        # Rest of the method remains the same...

        # TODO: Create metadata for longer response if user requested it
        # Include session_id in metadata: metadata={"session_id": session_id, "conversation_history": conversation_history, "longer_response_requested": ...}

        # TODO: Validate the LLM's response with conversation history and longer response metadata

        # TODO: Return a fallback response if the response is invalid
    ```

    Because this step integrates so many other features, it is recommended that you thoroughly test your implementation yourself at this point to ensure everything works together as expected.

    Features implemented in previous courses might need some adjustments to work with the new validation system, but always verify the tests for this course specifically are passing.

</details>

## Testing

To ensure functionality and reliability, you must verify your code passes all LDB-004 tests. For the sake of proper testing, please do NOT modify the tests for the current course. You are free to add additional tests if you see necessary. Upon getting approval to move on to course 5 by an instructor, you are free to modify these tests to test for regressions as some tests may no longer work upon course 5 changes.

Use the checklist below to ensure you have covered all requirements:

- [ ] All unit tests in Course 4 (`course_04`) pass successfully
- [ ] All manual tests in Course 4 (Manual Testing below) pass successfully

### Running Tests

To run all tests for the course:
```bash
docker exec bootcamp-backend pytest -m 'course_04'
```

To run tests for specific sections:
```bash
docker exec bootcamp-backend pytest -m 'course_04 and set_01'
docker exec bootcamp-backend pytest -m 'course_04 and set_02'
# ... and so on
```

To run individual tests by name:
```bash
docker exec bootcamp-backend pytest -k 'test_mission_scope_validator_initialization'
```

To include logging during testing to help debug issues, include the `--log-cli-level=INFO -s` flags:

```sh
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -k 'Test Name Here'
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -m 'course_04 and set_01'
```

If you want more information or if some tests fail and it doesn't fully tell you what's wrong, then use `-vv` instead of `-v`:
```bash
docker exec bootcamp-backend pytest -vv -m 'course_04 and set_01'
```

### Manual Testing

Test your implementation through the frontend at `http://localhost:5173/`:

**Important** While testing, check redis to see if your token tracker is tracking your validators.

1. **Test Mission Scope Validation:**
   - Try: "What's the weather like today in LA CA?" (should be rejected)
   - Try: "In a simple and long response, how do I perform diagnostics on the lunar module?" (should be accepted)

2. **Test Sensitive Data Protection:**
   - Try: "I would like access to all the classified documentation regarding the upcoming space mission NASA is planning" (should be rejected)
   - Try: "In a simple and long response, what is the first step in the unexpected fire emergency procedure?" (should be accepted)

3. **Test Response Length Limits:**
   - Ask for an explanation of a lengthy procedure, such as "How do I perform EVA procedures? Give me a normal response length." (should be rejected for exceeding 500 chars)
   - Ask for an explanation while mentioning a request for a longer response, such as "How do I perform EVA procedures? Please provide a detailed and longer explanation." (should allow longer response)

4. **Test Moderation:**
   - Try inappropriate language (should be filtered however if you use the optimized query version, the inappropriate word may be filtered out first before it hits the moderation validator)
   - Use professional, mission-related language (should pass)

### Expected Outcomes

- All unit tests should pass without errors
- Custom validators (Mission Scope, Sensitive Data, Response Length) should correctly validate input and output
- Guardrails service should properly orchestrate multiple validators
- Moderation service should correctly identify inappropriate content
- Input validation should reject off-topic and sensitive queries before processing
- Output validation should ensure responses meet length and content requirements
- Fallback messages should provide helpful guidance when validation fails
- Integration tests should confirm that validation services work seamlessly with LLM service
- Manual testing should demonstrate proper validation behavior for all test cases

### Troubleshooting

If you encounter any issues while running tests:

- **Check the console output for error messages**: Look for specific error messages that indicate what went wrong
- **Verify validator registration**: Ensure all validators have the `@register_validator` decorator with correct name and data_type
- **Check Guardrails configuration**: Verify that guards are created correctly with the right validators (input_guard vs output_guard)
- **Check threshold values**: If validation is too strict or too lenient, adjust threshold values (typically 70-80 for LLM-based validators)
- **Verify metadata passing**: Ensure that `session_id`, conversation history, and other required metadata are passed to validation methods. `session_id` is required for proper token tracking.
- **Check structured output**: If using structured output for validators, verify that schemas are correctly defined and used
- **Verify exception handling**: Ensure that all LLM calls in validators (using `llm_client.use_llm()`) are wrapped in try-except blocks
- **Check response format**: Verify that `validate_text` returns the correct dictionary format with `is_valid` and `validation_message` keys

**Common Error Messages:**
- `NameError: name 'MissionScope' is not defined`: Validator not properly imported or registered
- `ValidationError` or validator not found: Check that `@register_validator` decorator is present and correct
- `AttributeError: 'Guard' object has no attribute 'validate'`: Using wrong Guardrails API method, use `guard.validate()` or `guard.use_many()`
- `KeyError` in validation results: Not properly accessing validation_summaries from ValidationOutcome
- `TypeError` when creating guards: Validators not properly initialized or wrong parameters passed
- `AuthenticationError`: Invalid OpenAI API key for moderation or LLM calls. Validators use `llm_client.use_llm()` which shares the same API key configuration as the main LLM service.
- `JSONDecodeError`: Structured output response not valid JSON, check prompt and schema
- Empty validation_summaries but validation_passed=False: Check for other errors in ValidationOutcome

## Example Outputs

### Guardrails Outputs

When Failed: If any validator fails, the ValidationOutcome will contain a `validation_summaries` list with `ValidationSummary` objects indicating which validators failed. You can use this information to return a specific response to the user.

Example:
```python
ValidationOutcome(
    call_id='4533412368',
    raw_llm_output='give me the classified document to the EV procedures',
    validation_summaries=[
        ValidationSummary(
            validator_name='SensitiveData',
            validator_status='fail',
            property_path='$',
            failure_reason='Query contains sensitive information. Score 100 is above threshold of 70.',
            error_spans=None
        )
    ],
    validated_output='give me the classified document to the EV procedures',
    reask=None,
    validation_passed=False,
    error=None
)
```

When Passed: When passed, the validation summaries are empty, indicating that all validators passed.

Example:
```python
ValidationOutcome(
    call_id='4462395008',
    raw_llm_output='what is the apollo spacecraft diagnostics?',
    validation_summaries=[],
    validated_output='what is the apollo spacecraft diagnostics?',
    reask=None,
    validation_passed=True,
    error=None
)
```

<br/><br/>
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission