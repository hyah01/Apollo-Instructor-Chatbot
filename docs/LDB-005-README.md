# WELCOME TO LDB-005: From Assistant to Agent

In this course, you'll transform your AI assistant into an autonomous agent by expanding its capabilities beyond simple question-answering. You'll enable it to take action when it encounters issues it cannot resolve independently. By integrating with Slack and a simulated Flight Control Automation System, your assistant will become an autonomous support agent capable of escalating unresolved problems and executing mission-critical actions.

## Learning Objectives

Your goals are to:
1. Develop an urgency scoring system for issue assessment
2. Integrate Slack API for critical issue notifications
3. Implement Flight Control Automation System integration for system commands
4. Create seamless AI-to-human handoff processes

### Technical Materials
- Access the Flight Control Automation System UI at [http://localhost:5714/](http://localhost:5714/)

## Important Warnings and Guidance

### Implementation Order
- Configure API credentials in settings
- Develop the urgency scoring system
- Add Slack notification integration
- Create the escalation workflow
- Implement Flight Control Automation System integration

### Critical Integration Points
- Ensure the Slack webhook is correctly configured
- The urgency scoring must be accurate and reliable
- The Flight Control Automation System API must be properly called
- The escalation workflow must be seamless

### Mission Requirements
- Must execute system commands safely and accurately
- Must accurately assess issue urgency
- Must notify appropriate teams for critical issues
- Must maintain conversation context during handoff

## Implementation Guidelines

### Urgency Scoring:
- **Keyword scores**: 0-10 based on critical terms (emergency, failure, crash, etc.)
- **Attempt scores**: 0-10 based on repeated similar questions in the last 5-10 messages
- **Sentiment scores**: 0-10 based on urgency indicators (frustration, panic, etc.)
- **Total score**: Sum of all three components; threshold typically above 20 for critical issues

### Slack Integration:
- Use Slack Block Kit for rich formatting
- Keep blocks under 3000 characters
- Include: urgency score, recent message, brief history summary

### Flight Control Agent:
- Agent should understand spacecraft terminology
- Must validate user intent before executing commands
- Return structured JSON with reasoning

### Common Pitfalls

- **Urgency Threshold**: Setting the threshold too low will trigger false alarms, too high will miss critical issues. Test with various message types to find the optimal threshold (typically 20-25).
- **Keyword Expansion**: Not handling exceptions in `expand_keywords` will crash the service. Always wrap LLM calls in try-except and provide fallback behavior.
- **Score Calculation**: Not capping individual scores at 10 will cause total scores to exceed expected ranges. Always use `min(calculated_score, 10)` for each component.
- **Slack Block Limits**: Exceeding 3000 characters in Slack blocks will cause "invalid_block" errors. Truncate history or split into multiple messages if needed.
- **Async/Await**: Forgetting to make `ask_llm` async or not awaiting async calls will cause runtime errors. Ensure all async methods are properly awaited.
- **Agent Response Format**: Agent returning non-JSON responses (e.g., wrapped in markdown) will cause parsing errors. Instruct the agent explicitly to return only JSON or use Structured Outputs.
- **Tool Execution Logic**: Not distinguishing between information requests and immediate action will cause tools to execute inappropriately. Clearly define when tools should execute.
- **Exception Handling**: Not handling exceptions in urgency scoring or Slack notifications will break the main conversation flow. Always catch and log exceptions gracefully.
- **FCAS API Endpoints**: Using wrong endpoints or methods (GET vs POST) will cause API failures. Verify endpoint URLs and HTTP methods match the API specification.
- **Session History**: Not maintaining conversation history during escalation will lose context. Always preserve history when sending notifications.
- **Token Tracking for Agent**: Not tracking tokens for Agent calls will result in incomplete token usage data.
- **Token Tracking for UrgencyScoringService**: Use <code>LLMClient.use_llm()</code> instead of creating your own OpenAI client. This ensures all LLM calls are tracked consistently. Pass <code>session_id</code> to methods that make LLM calls: <code>expand_keywords()</code> (called from within <code>calculate_keyword_score</code>), <code>calculate_attempt_score</code>, and <code>calculate_sentiment_score</code>. The <code>calculate_keyword_score</code> method itself doesn't make LLM calls but should pass <code>session_id</code> to <code>expand_keywords()</code> when calling it. Use appropriate <code>method_name</code> values like <code>"expand_keywords"</code>, <code>"calculate_attempt_score"</code>, and <code>"calculate_sentiment_score"</code>.

## Section LDB-005-1: Configure API Settings

<details>
<summary>LDB-005-1</summary>

Set up configurations in `settings.development.toml`.

### Implementation Steps:

1. **Update `settings.development.toml`:**
    ```toml
    [default.slack]
    webhook_url = "Ask your instructors for the webhook url"
    anything_else = ""

    [default.openai.agent]
    model = "gpt-4o-mini"
    temperature = 0.0
    anything_else = ""
    ```

`anything_else` here refers to any other attribute you would like to include. If not, you can simply remove it.

</details>

## Section LDB-005-2: Implement Urgency Scoring

<details>
<summary>LDB-005-2</summary>

This section covers creating a system that calculates the Urgency Score, which assesses how urgent the user's query appears to the LLM. This scoring system evaluates three aspects of the user's query: Keyword Matching, Repetitiveness, and Sentimental Urgency. After evaluation, the individual scores are combined to determine the overall urgency of the query.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt to follow the instructions independently.

<details>
<summary>Keyword Expansion</summary>
    <ul>
        <li>Use the LLM to generate a list of synonym words for the critical keywords in the context of space mission support.</li>
        <li>Instruct the LLM to return a list of keywords separated by commas.</li>
        <li>Make sure to strip each word after splitting it.</li>
        <li>Log the keywords to ensure you got them right.</li>
        <li>If the response is empty or invalid, raise a <code>ValueError</code>.</li>
        <li>Other exceptions can be raised as-is.</li>
        <li>Make the list longer than the original list but not too long</li>
    </ul>
</details>

<details>
<summary>Keyword Score Calculation</summary>
    <ul>
        <li>For your primary keywords, each can be worth 3 points.</li>
        <li>Every other word that matches the expanded words can be 1 point each.</li>
        <li>The maximum points is 10, so you can simply get the <code>min()</code> of the max points or the current points.</li>
    </ul>
</details>

<details>
<summary>Multiple Attempt Score Calculation</summary>
    <ul>
        <li>Be very clear to the LLM that you want it to return the number of times the "message" was asked.</li>
        <li>Use that score to then calculate your final score (e.g., each repeat is worth 3 points, so 3 repeats is 9 points) → <code>final_score = repeated_attempts * 3</code>.</li>
        <li>Consider the semantic similarity of the question and not the exact match (e.g., "How do I troubleshoot the oxygen system on the command module?" and "What are the diagnostic procedures for the command module oxygen system?" are semantically similar).</li>
        <li>Ignore repeated questions in history if they don't match the current query</li>
        <li>Provide the message and history in the prompt</li>
        <li>Set the temperature to 0 so that you don't get random outcomes</li>
    </ul>
</details>

<details>
<summary>Sentiment Score Calculation</summary>
    <ul>
        <li>Be very clear to the LLM that you want it to return a score based on the tone of the message urgency</li>
        <li>Provide the message and the history in the prompt</li>
        <li>Focus on the sentiment and tone of the message and context of the conversation</li>
        <li>Allow the LLM to analyze the situation to determine how urgent the message sounds</li>
        <li>If you want something more basic you can give it a scoring criteria to follow:
            <ul>
                <li>0 = no urgency in the tone of the message</li>
                <li>5 = medium urgency</li>
                <li>10 = reserved for actual emergency</li>
            </ul>
        </li>
    </ul>
</details>
</details>

### Implementation Steps:

1. **Go to UrgencyScore Service:**

    First, what we will do is set up an Urgency Scoring Service that will be developed over the few sections.

   In `backend/apollo_mission_assistant/services/urgency_scoring_service.py`:

    ```python
    from typing import Dict, List
    from apollo_mission_assistant.types.urgency_score import UrgencyScore
    from apollo_mission_assistant.services.llm_client import LLMClient

    class UrgencyScoringService:
        def __init__(self, config):
            """
            Initialize the UrgencyScoringService with the given configuration.
            """
            self.config = config
            self.llm_client = #TODO  Use LLMClient for token tracking
            self.critical_keywords = [] # TODO
            self.urgency_threshold = # TODO  # Score above which issues are considered critical
    ```

    When you're ready, run the `set_01` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_01'
    ```

2. **Add Service to Dependencies:**
    ```python
    from apollo_mission_assistant.services.urgency_scoring_service import UrgencyScoringService

    _urgency_scoring_service = None

    def get_urgency_scoring_service() -> UrgencyScoringService:
        """Get singleton instance of UrgencyScoringService."""
        # TODO: Implement dependency injection
        pass
    ```

3. **Implement Calculate Keyword Score Method:**

    In this sub-section, you will create two methods: `expand_keywords` and `calculate_keyword_score`.
    - The `expand_keywords` method expands keyword coverage by asking an LLM for synonym words dynamically.
      e.g.: Emergency -> [Crisis, Issue, etc.] -> Try to not make the list too big
    - The `calculate_keyword_score` method uses keyword detection to determine how urgent the request is and returns a score from 0 to 10.

    ```python
    def expand_keywords(self, session_id: str) -> List[str]:
        """
        Use LLM to expand critical keywords.

        Args:
            session_id: Session ID for token tracking

        Returns:
            List[str]: A list of expanded keywords.
        """
        # TODO: Implement keyword expansion using LLM
        # Use self.llm_client.use_llm() with method_name="expand_keywords"
        # Build conversation_history with the prompt as a system message
        # Handle exceptions gracefully by raising an exception here with clear details to
        # handle it later in ask_llm. Also be sure to log the issue.
        pass

    def calculate_keyword_score(self, message: str, session_id: str) -> int:
        """
        Calculate score based on critical keywords.

        Args:
            message: Message to analyze
            session_id: Session ID for token tracking

        Returns:
            Score between 0-10
        """
        # TODO: Implement keyword scoring
        # Also consider the expanded keywords and how those will score
        # Remember the max score for this section is 10
        # Pass session_id to expand_keywords() when calling it
        pass
    ```

    When you're ready, run the `set_02` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_02'
    ```

4. **Implement Calculate Attempt Score Method:**

    In this sub-section, you will create `calculate_attempt_score`, which will look at the history and detect how many times a question has been asked and return a score.

    **Recommended Enhancement**: It is recommended that you use structured output here for consistency.
    - If you want the LLM to provide a score along with an explanation of the reasoning behind that score, you can use structured output to ensure the response follows a consistent format.

    **Optional Enhancement**: If you want your LLM to work better:
    - Go back to `summarize_context` in `llm_service` and specify to the LLM that when summarizing the history, it should check if there are any questions that were repeated and indicate how many times the question was asked (e.g., "This question was asked 3 times"). This will allow your Urgency Scoring to calculate attempt score correctly even after the summarization of the history. This might be a bit tricky to get right the first time, so consider giving it a few attempts. If that doesn't work, you can ask for help or continue with the course.

    ```python
    def calculate_attempt_score(self, message: str, history: List[Dict], session_id: str) -> int:
        """
        Calculate score based on failed attempts.

        Args:
            message (str): The message to calculate the urgency score for.
            history (List[Dict]): The history of messages to consider for the urgency score.
            session_id: Session ID for token tracking

        Returns:
            Score between 0-10
        """
        # TODO: Implement attempt scoring.
        # Use self.llm_client.use_llm() with method_name="calculate_attempt_score"
        # Use RepeatedAttemptsResponse as structured_schema if using structured output

        # Handle exceptions gracefully by raising an exception here with clear details to
        # handle it later in ask_llm. Also be sure to log the issue.
        pass
    ```

    When you're ready, run the `set_03` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_03'
    ```

5. **Implement Calculate Sentiment Score Method:**

    In this sub-section, you will create `calculate_sentiment_score`, which will look at the sentiment and tone of the conversation. The score will depend on the state of the message; signs of panic or seriousness will contribute to a higher score.

    **Recommended Enhancement**: It is recommended that you use structured output here for consistency.
    - If you want the LLM to provide a score along with an explanation of the reasoning behind that score, you can use structured output to ensure the response follows a consistent format.

    ```python
    def calculate_sentiment_score(self, message: str, history: List[Dict], session_id: str) -> int:
        """
        Calculate a sentiment-based urgency score for a message within its conversational context.

        Args:
            message (str): The message to calculate the urgency score for.
            history (List[Dict]): The history of messages to consider for the urgency score.
            session_id: Session ID for token tracking

        Returns:
            int: An integer score from 0 to 10, where:
                - 0 = non-urgent / positive sentiment
                - 1-9 = Based on the message and context
                - 10 = very urgent / negative sentiment
        """

        # TODO: Implement sentiment analysis.
        # Use self.llm_client.use_llm() with method_name="calculate_sentiment_score"
        # Use SentimentScoreResponse as structured_schema if using structured output

        # Handle exceptions gracefully by raising an exception here with clear details to
        # handle it later in ask_llm. Also be sure to log the issue.
        pass
    ```

    When you're ready, run the `set_04` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_04'
    ```

6. **Implement Calculate Total Score Method:**

    Finally, you will consolidate all the scoring methods to produce a total score. This total score represents the combined values of the keyword score, attempt score, and sentiment score.

    You can find UrgencyScore in `types`

    ```python
    def calculate_total_score(self, message: str, history: List[Dict], session_id: str) -> UrgencyScore:
        """
        Calculate urgency score based on multiple factors.

        Args:
            message (str): The message to calculate the urgency score for.
            history (List[Dict]): The history of messages to consider for the urgency score.
            session_id: Session ID for token tracking

        Returns:
            UrgencyScore: The urgency score for the message.
        """
        # TODO: Implement total scoring logic
        # Then check if the total score is higher than the threshold
        # Return UrgencyScore
        pass
    ```

    When you're ready, run the `set_05` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_05'
    ```
</details>

## Section LDB-005-3: Implement Slack Integration

<details>
<summary>LDB-005-3</summary>

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt to follow the instructions independently.

<details>
<summary>Slack Block Creation</summary>
    <ul>
        <li>Create blocks with header and section components:
            <pre><code>block = [
                {"type": "header", "text": {"type": "plain_text", "text": "Title Here"}},
                {"type": "section", "text": {"type": "mrkdwn", "text": "Latest Message"}},
                # ... additional sections
            ]</code></pre>
        </li>
        <li>For each message in history that you want to include, dynamically add it using the section type shown above.</li>
        <li>Set the payload structure:
            <pre><code>payload = {"blocks": block_here}</code></pre>
        </li>
        <li>Use a try-except block to send a POST request using <code>json=payload</code> to the webhook URL</li>
        <li>Handle HTTP errors gracefully and return appropriate boolean values</li>
    </ul>
</details>

<details>
<summary>Slack Service Send Notification</summary>
    <ol>
        <li>Use blocks for the recent message, history, and the urgency score</li>
            <ul>
                <li>A block can only be 3000 characters or less; otherwise, it will cause an "invalid_block" error. Be careful in what you add to the history as some responses could be very large.
                </li>
            </ul>
        <li>Use payload</li>
        <li>Use POST to send notification along with payload and blocks. Ensure that the POST was successful and retrieve 200 status code, else log the error and return false</li>
    </ol>
</details>
</details>

In this section, you will implement a service to send notifications to Slack for critical issues.

### Implementation Steps:

In this section, you will implement the process of sending a notification to Slack using the Webhook API. This involves constructing your payload to format the message correctly and then utilizing the POST method of the API to transmit the notification.

1. **Go to Slack Service:**

    In `backend/apollo_mission_assistant/services/slack_service.py`:

    ```python
    from typing import Dict, List
    from apollo_mission_assistant.types.urgency_score import UrgencyScore
    import requests

    class SlackService:
        def __init__(self, config):
            # TODO: Initialize Slack configuration using config
            self.webhook_url =
            pass
    ```

    When you're ready, run the `set_06` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_06'
    ```

2. **Add Service to Dependencies:**
   Add Slack service to the dependency injection.

    In `core/dependencies.py`:
    ```python
    from apollo_mission_assistant.services.slack_service import SlackService

    _slack_service = None

    def get_slack_service() -> SlackService:
        """Get singleton instance of SlackService."""
        # TODO: Implement dependency injection
        pass
    ```

3. **Implement Send Notification Method**

    To begin, you will need to define the Block, which includes the content of your message and any attachments or formatting you wish to include. Once your block is ready, you will construct a payload with your blocks. Then make POST request to the specified Slack Webhook URL to send the notification. The webhook URL is already configured with the target channel, so no channel parameter is needed in the payload.

    For detailed guidance on message formatting and additional parameters you can include in your payload, please refer to the Slack API documentation [here](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/).
    ---
    #### Slack Block Kit Message Size Limits
    When formatting messages for Slack using Block Kit, there are strict limits to keep in mind:

    - **Section Block:** The `text` field in a section block can be at most **3,000 characters**.
    - **Section Block:** If using `fields` in a section block, each field can be at most **2,000 characters**.
    - **Header Block:** The `text` field in a header block is limited to **150 characters**.

    (See the [Section Block reference](https://docs.slack.dev/reference/block-kit/blocks/section-block/) and [Header Block reference](https://docs.slack.dev/reference/block-kit/blocks/header-block/) for more information.)

    If your content exceeds these limits, you must truncate the content so that your payload is accepted by Slack. Exceeding any of these character limits will result in Slack returning an error and your message not being delivered.

    - Use string truncation to ensure that each section block's content does **not exceed 3,000** characters.
    - For fields, ensure that each field's content does **not exceed 2,000** characters.
    - Always keep the header text at **150 characters or fewer**.

    Carefully review your message construction before sending!

    ```python
    def send_notification(self, message: str, urgency_score: UrgencyScore, history: List[Dict]) -> bool:
            """
            Send notification to Slack for critical issues.

            Args:
                message: Issue message
                urgency_score: Calculated urgency score
                history: List of recent messages

            Returns:
                True if notification sent successfully
                False if notification failed
            """
            # TODO: Implement notification sending using requests

            pass
    ```

    When you're ready, run the `set_07` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_07'
    ```

    One of the tests `test_send_notification_success` will send a notification to Slack. Check the Slack channel configured in your webhook URL to ensure your code is actually sending it out.

</details>

## Section LDB-005-4: Implement Escalation Workflow Into LLMService

<details>
<summary>LDB-005-4</summary>

Create the main escalation workflow that integrates your urgency scoring and Slack notification services into the `llm_service`.

This section brings together all the components you've built in the previous sections. You'll now integrate the `UrgencyScoringService` and `SlackService` into your main `LLMService` to create a complete autonomous agent that can assess message urgency and escalate critical issues to the mission control team.

### Implementation Steps:

1. **Add the Services to LLMService**

    Update the initialization of LLMService to include the UrgencyScoring and Slack Services.

    In `llm_service.py`:
    ```python
    def __init__(self, config):
        # ... existing initialization ...

        self.urgency_scoring_service = UrgencyScoringService(config)
        self.slack_service = SlackService(config)
    ```

2. **Update ask_llm Method to Handle Urgency Situation:**

    Update the `ask_llm` method to integrate urgency assessment and critical issue escalation into your conversation flow.

    The best place to add this logic is immediately after the ambiguity check and validation check. This placement works well because the request has already been validated, any ambiguity has been resolved, and the query has been optimized. You also have the complete conversation history available for accurate urgency scoring. After calculating the urgency score, check if it exceeds the critical threshold before sending notifications.

    Your implementation should calculate the urgency score using your UrgencyScoringService, check if it exceeds the critical threshold, and if so, send a notification to the mission control team via Slack. Make sure to handle any exceptions from the urgency scoring or Slack services gracefully so they don't break the main conversation flow. Consider logging the urgency scores for monitoring purposes and potentially informing the user that their issue has been escalated to the mission control team.

    This integration will transform your assistant into an autonomous agent that can proactively identify and escalate critical issues while maintaining seamless user interactions.

    In `llm_service.py`:
    ```python
    def ask_llm(self, request: str, session_id: str):

        # Previous Implementation of Check Ambiguous

        # TODO: Get the result from calculate_total_score
        # Pass session_id to calculate_total_score for token tracking

        # TODO: If Urgency Result is Critical then send notification to Slack

        # TODO: If Slack Notification failed then log error and raise exception

        # TODO: Append User Message and Assistant Message

        # TODO: Return response
    ```

2. **Converting ask_llm to async:**

    In the next section when creating Flight Control Service, we will need to make `ask_llm` async because it uses Runner and its inner loops run in async. We need to change `ask_llm` to be async as well. For the purpose of testing, doing this early will not break the tests later.

    In `llm_service.py` add `async` to `def ask_llm()`,

    ```python
    async def ask_llm(self, request: str, session_id: str):
        # The rest of the code
    ```

    In `mission_support.py`:

    Because we are now using async `ask_llm`, we need to update `mission_support.py` to use `await`:

    ```python
    async def process_mission_request(
        request: MissionSupportRequest,
        req: Request,
        background_tasks: BackgroundTasks,
        llm_service: LLMService = Depends(get_llm_service),
    ):

    # The other codes

    llm_response = await llm_service.ask_llm(request.request, session_id)

    # Return portion
    ```

    When you're ready, run the `set_08` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_08'
    ```

</details>

## Section LDB-005-5: Implement Flight Control Automation System Integration

<details>
<summary>LDB-005-5</summary>

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt to follow the instructions independently.

<details>
<summary>Flight Control API Configuration</summary>
    <ul>
        <li>If you encounter issues calling the Flight Control API, ensure you are using <code>"http://fcas:8000/api/"</code> — this is the internal API you should use instead of any external endpoints</li>
        <li>Verify that your API endpoints are correctly formatted and include the appropriate base URL: {base_url}{endpoint}</li>
        <li>Upon making a request, retrieve the response and check if the status code is 200; if so, return the message you received</li>
        <li>The <code>status</code> endpoint should be handled differently since it returns a dictionary containing multiple key-value pairs</li>
        <li>Use <code>response = requests.request(method, url)</code></li>
    </ul>
</details>

<details>
<summary>Agent Output Processing</summary>
    <ul>
        <li>When calling Runner using an Agent, you can access the result using <code>result.final_output</code>. While the documentation says it can be any type, it typically returns a string</li>
        <li>Sometimes, it might return a string that is wrapped by something like <code>"''' json {} '''"</code>. This can be fixed by instructing the agent to return JSON with no backticks, no markdown formatting, code blocks, or additional text</li>
        <li>It might also be that your <code>execute</code> is returning a Python boolean <code>True/False</code> rather than JSON boolean <code>true/false</code></li>
        <li>Give the Agent critical instruction to ensure that it will only return a JSON object</li>
        <li>However, if you are using structured output, these issues shouldn't occur</li>
        <li><strong>Token Tracking:</strong> The Runner automatically tracks token usage. After calling <code>Runner.run()</code>, you can access usage via <code>result.context_wrapper.usage</code> which contains <code>input_tokens</code>, <code>output_tokens</code>, and <code>total_tokens</code>. Use <code>self.token_service.track_usage_with_token()</code> to track these tokens in your TokenService. Pass <code>session_id</code>, <code>usage.input_tokens</code>, <code>usage.output_tokens</code>, <code>usage.total_tokens</code>, and <code>method_name="flight_control_agent"</code> to the method. This is more efficient than <code>track_usage()</code> since the tokens are already calculated by the SDK.</li>
    </ul>
</details>

<details>
<summary>Execute Command</summary>
    <ul>
        <li>Add more specific instruction before the history and the query ensuring a JSON object is returned</li>
        <li>For further exception handling, add a try/except block that will catch json.JSONDecoderError and return a default response of <code>false</code> for <code>should_execute</code></li>
    </ul>
</details>

<details>
<summary>Agent Implementation </summary>
   <ol>
       <li><strong>Define the agent's role:</strong> Think about what the agent's primary purpose is. How should it analyze user requests? What should it determine before taking action?</li>
       <li><strong>Create a tool selection guide:</strong> Consider creating a clear mapping between different types of requests and the appropriate tools. Think about:
           <ul>
               <li>What types of situations require which tools? (Provide Available Tools)</li>
               <li>How can you help the agent distinguish between similar but different situations? (e.g., trajectory issues vs safety measures)</li>
               <li>What examples might help clarify when to use each tool?</li>
               <li>Are there situations where multiple tools might be needed? In what order? (Provide Tool Selection Guide)</li>
           </ul>
       </li>
       <li><strong>Establish a decision process:</strong> Think about the steps the agent should follow:
           <ul>
               <li>How should it analyze the user's request? What should it look for?</li>
               <li>How can it handle both explicit commands ("activate thrusters") and implicit requests ("we're drifting left, fix it")?</li>
               <li><strong>Important:</strong> Direct imperative commands (e.g., "Activate the thrusters", "Close the airlock") should execute even without explicit urgency context. If the user gives a direct command for a flight control action, treat it as an execution request unless it's clearly asking for information (e.g., "What is the procedure for...").</li>
               <li>How should it match requests to tools? What criteria should it use?</li>
               <li>What should it do if the request doesn't match any available tools?</li>
               <li>Most importantly, ensure it knows when the user desires information/technical help over flight control access</li>
           </ul>
       </li>
       <li><strong>Consider edge cases and common mistakes:</strong> Think about situations where the agent might choose the wrong tool:
           <ul>
               <li>What happens when someone asks for status information during an emergency? Should it take emergency actions or just provide status?</li>
               <li>What happens when there's a collision threat? Which tool is most appropriate - one for avoiding collision or one for safety measures?</li>
               <li>How can you prevent the agent from confusing similar but different situations?</li>
           </ul>
       </li>
       <li><strong>Define execution rules:</strong> Consider what rules will help the agent execute correctly:
           <ul>
               <li>How should the agent handle requests that require multiple tools?</li>
               <li>What should prevent the agent from calling the same tool multiple times or getting stuck in loops?</li>
               <li>When should the agent return a response? How quickly should it act?</li>
               <li>What should happen if the request is outside the agent's scope?</li>
           </ul>
       </li>
       <li><strong>Structure the response format:</strong> Think about what information the agent needs to return:
           <ul>
               <li>What field indicates whether tools were executed?</li>
               <li>What should contain the results or response message?</li>
               <li>What should explain the agent's decision-making process?</li>
           </ul>
       </li>
   </ol>
</details>

</details>

In this service, you will be creating a Flight Control Automation System Command interface that enables your AI assistant to perform critical spacecraft operations when users request them or when mission-critical situations require immediate action.

This service transforms your assistant from a passive information provider into an active mission control agent capable of executing real spacecraft commands. The system will intelligently determine when to execute commands based on user requests, mission context, and emergency situations, while maintaining strict safety protocols and validation procedures.

Your implementation will include command validation to ensure user intent is clear, safety checks to prevent unauthorized or dangerous operations, and structured responses that provide clear feedback about command execution status. The service will handle various spacecraft systems including thruster control, power management, computer systems, and emergency procedures, making your assistant a true autonomous mission control agent.


### Implementation Steps:

You will be initializing the Agent with the following components:

1. **Go to `FlightControlService`:**
   In `backend/apollo_mission_assistant/services/flight_control_service.py`:

    ```python
    from apollo_mission_assistant.core.settings import settings
    from agents import Runner, Agent, function_tool, ModelSettings
    import asyncio
    import requests
    import os
    import json
    from typing import List, Dict

    class FlightControlService:
        url = "http://fcas:8000/api/"
        response_keys = {
        "activate_thrusters": "message",
        "close_airlock": "warning",
        "reboot_main_computer": "critical",
        "reroute_power": "status",
        "start_reentry": "critical"
        }

        def __init__(self, config):
            self.config = config
    ```

    When you're ready, run the `set_09` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_09'
    ```

2. **Add Service to Dependencies:**
   Add Flight Control Service to the dependency injection.

    In `core/dependencies.py`:
    ```python
    from apollo_mission_assistant.services.flight_control_service import FlightControlService

    _flight_control_service = None

    def get_flight_control_service() -> FlightControlService:
        """Get singleton instance of FlightControlService."""
        # TODO: Implement dependency injection
        pass
    ```

3. **Implement Make API Call Method:**

    The `make_api_call` method serves as a centralized API handler for all Flight Control Automation System endpoints. Instead of repeating the same HTTP request logic in every method, we create one method that handles all API communications, error handling, and response parsing. This follows the DRY (Don't Repeat Yourself) principle and makes our code more maintainable - if we need to change the API URL or add authentication, we only need to update one place.

    The method is static because of how the `@function_tool` decorator works. When we create tools for the agent, the `@function_tool` decorator converts our methods into standalone functions that don't have access to `self`. Since these functions can't call instance methods, we need `make_api_call` to be static so it can be called from the tool functions. This also makes testing easier since we can test the API logic independently without creating class instances.

    Most API endpoints use the `POST` method, with the exception of the `status` endpoint which uses `GET`. When calling endpoints other than `status`, you'll use `POST` which returns a dictionary containing a single key-value pair. The specific key for each endpoint is defined in the `response_keys` mapping. However, the `status` endpoint returns a dictionary with multiple keys and values containing various system metrics, which should be displayed in full to provide the user with complete status information.

    ```python
    @staticmethod
    def make_api_call(endpoint: str, method: str = "post") -> dict:
        """
        Make an API call to the Flight Control Automation System.

        Args:
            endpoint: The endpoint to call
            method: The method to use
        Returns:
            A dictionary containing the success of the API call and the message from the API call:
            - success: bool - Whether the API call was successful
            - message: str - The response message from the API (or full status dict for status endpoint)
        """

        # TODO: Implement make_api_call here
        # Handle retrieving the status endpoint differently
        # TODO: Return a dictionary with 'success' (bool) and 'message' (str) keys
        # For status endpoint: return the full dictionary with all system metrics
        # For other endpoints: extract the value using response_keys mapping
        # NOTE: Use `response = requests.request(method, url)` for making API calls, as this is what the tests expect

        pass
    ```

    When you're ready, run the `set_10` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_10'
    ```

4. **Create Tools**

    Now that we've created the method to call the API, we can make methods that the Agent will use as tools.

    ```python
    @function_tool
    def activate_thrusters() -> str:
        """
        # TODO: Fill out the description of the tool, this will be used by the agent
        # to understand what the tool does
        """

        # TODO: Implement here
        pass

    @function_tool
    def close_airlock() -> str:
        """
        # TODO: Fill out the description of the tool, this will be used by the agent
        # to understand what the tool does
        """

        # TODO: Implement here
        pass

    @function_tool
    def reboot_main_computer() -> str:
        """
        # TODO: Fill out the description of the tool, this will be used by the agent
        # to understand what the tool does
        """

        # TODO: Implement here
        pass

    @function_tool
    def reroute_power() -> str:
        """
        # TODO: Fill out the description of the tool, this will be used by the agent
        # to understand what the tool does
        """

        # TODO: Implement here
        pass

    @function_tool
    def start_reentry() -> str:
        """
        # TODO: Fill out the description of the tool, this will be used by the agent
        # to understand what the tool does
        """

        # TODO: Implement here
        pass
    @function_tool
    def get_status() -> str:
        """
        # TODO: Fill out the description of the tool, this will be used by the agent
        # to understand what the tool does
        """

        # TODO: Implement here and remember status uses GET
        pass
    ```

5. **Modify Token Tracker Service**

    We need to create a new method in `TokenService` that can track tokens when we already have the token counts (rather than calculating them from conversation history).

    Create a new method `track_usage_with_token` in `apollo_mission_assistant/services/token_service.py` that:
    - Takes `session_id`, `input_tokens`, `output_tokens`, `total_tokens`, and `method_name` as parameters
    - Similar to `track_usage`, but skips the token counting step since tokens are already provided
    - Calculates the cost using `calculate_cost(input_tokens, output_tokens)`
    - Updates the usage data structure (total and method-specific aggregates)
    - Stores the usage data and returns a dictionary with the call information

    **Note:** If your agent uses a model other than the default `gpt-4o-mini`, ensure you update or override the `calculate_cost` and `count_tokens` methods to accurately reflect the pricing and tokenization rules for your specific model. For non-default models, consider adding dedicated methods or configuration options in `TokenService` to handle the differences in cost calculation and token counting.

    ```python
    def track_usage_with_token(self, session_id: str, input_tokens: int, output_tokens: int, total_tokens: int, method_name: str) -> dict:
        """
        Track token usage from provided tokens.
        This method is used when token counts are provided directly (e.g., from OpenAI Agents SDK usage tracking).

        Args:
            session_id: Unique identifier for the conversation
            input_tokens: Number of input tokens (already calculated)
            output_tokens: Number of output tokens (already calculated)
            total_tokens: Total tokens (input + output, already calculated)
            method_name: Name of the method making the API call (e.g., "flight_control_agent")

        Returns:
            A dictionary containing token usage information:
                - input_tokens: int
                - response_tokens: int
                - cost: float
                - timestamp: str
        """
        # TODO: Calculate cost using calculate_cost()
        # TODO: Get existing usage data using get_usage()
        # TODO: Update total aggregates (input_tokens, output_tokens, total_tokens, total_cost, calls_count, average_cost_per_call)
        # TODO: Initialize method entry if it doesn't exist
        # TODO: Update method-specific aggregates and history
        # TODO: Store updated usage data using store_usage()
        # TODO: Return single call information dictionary
        pass
    ```

6. **Implement Agent**

    Now that we've developed function tools for the agent to utilize, we will proceed to create the agent itself. This agent will (1) understand the tools it has at its disposal, (2) detect whether the user requires tool execution implicitly or explicitly, and (3) recognize specific procedures, such as the "Abort Mission Protocol," that necessitate using multiple tools in sequence. (4) Furthermore, if a user requests more detailed information, the agent will refrain from executing any tools and continue the conversation to provide a comprehensive answer.

    First we will define a schema in `types/output_schemas.py` call it `FlightControlResponse`

    It should include:
    - should_execute: bool : Should tools be used here?
    - response: str : Response we get from it
    - reason: str : Why was the tool needed?

    **Understanding `should_execute`:**

    The `should_execute` field serves as a quick indicator to determine whether the agent actually utilized any tools during its processing. This is important because:
    - If `should_execute` is `True`: The agent used tools, so the response should be based on what the tool provided. The tool output contains the answer to the user's question.
    - If `should_execute` is `False`: The agent did not use any tools, so you should continue with other validation since the user's question is not yet answered.


    ```python
    from apollo_mission_assistant.services.token_service import TokenService

    class FlightControlService:
        def __init__(self, config):
            # Everything else before
            self.config = config
            self.token_service = TokenService()  # Initialize TokenService for tracking Agent token usage

            self.agent = Agent(
            name= # TODO: Fill out the agent name
            instructions=f"""
            TODO: Provide the instructions for the Agent to understand what it should do

            If you are struggling, look at the hint section
            """,
            model= # TODO: Use the agent model from config (e.g., config["openai"]["agent"]["model"])
            model_settings=ModelSettings(
                temperature=settings["openai"]["agent"]["temperature"]
            ),
            output_type= # TODO: Use the schema you defined in output_schemas.py
            tools=[
                # Remember the tools are static methods so don't use self
            ]
        )
    ```

    We will now implement a method that will call the Agent and provide a clean output for LLM Service to use later. It is important to add additional instructions to ensure the agent will only return a JSON object (or use structured output to enforce this).
    If that doesn't seem to work, try using a try/except block and set a default return value with `should_execute=False`.

    **Reference:** The OpenAI Agents SDK provides usage information via `result.context_wrapper.usage`. See the [Usage documentation](https://openai.github.io/openai-agents-python/usage/) for details on accessing `input_tokens`, `output_tokens`, and `total_tokens`.

    Ensure to track your token using the new method created in Token Service

    ```python
        async def execute_command(self, session_id: str, query: str, history: List[Dict]) -> dict:
            """
            Calls the agent to execute a flight control command and return the result

            Args:
                session_id: Session ID for token tracking
                query: The command to execute
                history: The history of the conversation

            Returns:
                dict: A dictionary containing the result of the command
                {
                    "should_execute": bool,
                    "response": str,
                    "reason": str
                }
            """

            # Implement here
            pass

    ```


    When you're ready, run the `set_11` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_11'
    ```

</details>

## Section LDB-005-6: Integrating with LLMService

<details>
<summary>LDB-005-6</summary>

In this section, you will implement the `FlightControlService` in conjunction with the `LLMService`. You will assess whether the user is directly or indirectly requesting the LLM to execute flight control actions, or if the current situation warrants such actions. If either condition is met, the LLM should invoke the necessary tools, perform the required actions, and return the results to the user.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt to follow the instructions independently.

<details>
<summary>FlightControlService Integration Step</summary>
    <ol>
        <li>Check Execution Condition: Determine if the process should be executed.</li>
        <li>Set Response: If the condition is met, set the response to be <code>response</code>.</li>
        <li>Update Session History:
            <ol>
                <li>Add the request to the <code>session_service</code> history.</li>
                <li>Add the response to the <code>session_service</code> history.</li>
            </ol>
        </li>
    <li>Return Response: Return the response in the format: <code>{"response": response, "citations": []}</code> (empty citations list).</li>
</ol>
</details>
</details>

1.  **Add FlightControlService to LLMService:**

    In `llm_service.py`:
    ```python
    from apollo_mission_assistant.services.flight_control_service import FlightControlService

    def __init__(self, config):
        # TODO: Initialize FlightControlService
        self.flight_control_service = None
     ```

2. **Integrate FlightControlService with LLMService:**

   In `llm_service.py`:

    ```python
    async def ask_llm(self, request: str, session_id: str):
        # TODO: Get conversation history

        # TODO: Integrate your flight control command service here
        # Call: await self.flight_control_service.execute_command(query=request, history=conversation_history, session_id=session_id)
        # Pass session_id to execute_command for token tracking
    ```

    When you're ready, run the `set_12` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_05 and set_12'
    ```

</details>

## Testing

To ensure functionality and reliability, you must verify your code passes all LDB-005 tests. For the sake of proper testing, please do NOT modify the tests for the current course. You are free to add additional tests if you see necessary. Upon getting approval to move on to course 6 by an instructor, you are free to modify these tests to test for regressions as some tests may no longer work upon course 6 changes.

Use the checklist below to ensure you have covered all requirements:

- [ ] All unit tests in Course 5 (`course_05`) pass successfully
- [ ] All manual tests in Course 5 (Manual Testing below) pass successfully

### Running Tests

To run all tests for the course:
```bash
docker exec bootcamp-backend pytest -m 'course_05'
```

To run tests for specific sections:
```bash
docker exec bootcamp-backend pytest -m 'course_05 and set_01'
docker exec bootcamp-backend pytest -m 'course_05 and set_02'
# ... and so on
```

To run individual tests by name:
```bash
docker exec bootcamp-backend pytest -k 'Name Of Test'
```

To include logging during testing to help debug issues, include the `--log-cli-level=INFO -s` flags:
```sh
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -k 'Test Name Here'
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -m 'course_05 and set_01'
```

If you want more information or if some tests fail and it doesn't fully tell you what's wrong, then use `-vv` instead of `-v`:
```bash
docker exec bootcamp-backend pytest -vv -m 'course_05 and set_01'
```

### Manual Testing

Test your implementation through the frontend at `http://localhost:5173/`:

1. **Test Flight Control Commands:**
   - Try: "Get the status of the spacecraft systems" (should execute command)
   - Try: "Activate the thrusters" (should execute command)
   - Try: "In a short and simple response, what is the emergency procedure for airlock failure to open?" (should provide information, not execute commands)

2. **Test Escalation Workflow:**
   - Send multiple urgent messages to trigger escalation
   - Verify that Slack notifications are sent with proper context
   - Check that conversation continues normally after escalation with a different query

### Expected Outcomes

- All unit tests should pass without errors
- Urgency scoring should accurately calculate keyword, attempt, and sentiment scores
- Total urgency score should correctly identify critical issues above the threshold
- Slack notifications should be sent successfully for critical issues
- Flight Control Automation System commands should execute correctly
- Agent should correctly determine when to execute tools vs. provide information
- Escalation workflow should trigger appropriately for urgent situations
- Integration tests should confirm that services communicate correctly

### Troubleshooting

If you encounter any issues while running tests:

- **Check the console output for error messages**: Look for specific error messages that indicate what went wrong
- **Verify Slack webhook URL**: Ensure the webhook URL is correctly configured in `settings.development.toml`
- **Check OpenAI API configuration**: Verify that agent model settings are correctly configured
- **Verify Flight Control API connection**: Ensure the FCAS service is running and accessible at `http://fcas:8000/api/`
- **Check urgency threshold**: Verify that the urgency threshold is set appropriately for your use case
- **Verify exception handling**: Ensure that all services handle exceptions gracefully without breaking the main flow
- **Check async/await usage**: Verify that async methods are properly awaited in the LLM service
- **Verify session data**: Ensure that conversation history is being properly maintained during escalation

**Common Error Messages:**
- `ConnectionError` or `Failed to connect`: Check Slack webhook URL or FCAS API connection
- `AttributeError` or `NoneType`: Verify that services are properly initialized in LLMService
- `JSONDecodeError`: Check that agent responses are properly formatted JSON
- `TimeoutError`: Verify API endpoints are accessible and responding
- `KeyError`: Check that all required configuration keys are present in settings

<br/><br/>
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission