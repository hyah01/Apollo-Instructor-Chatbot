# WELCOME TO LDB-006: Improved Tool Use with Reasoning Loops and MCP

In this course, you'll learn how to make your assistant dynamically interact with external tools, data sources, and services using a standardized interface: the Model Context Protocol (MCP). We'll be using AsyncOpenAI to build our agent, allowing it to automatically select, invoke, and reason with tools based on user input.

## Learning Objectives

Your goals are to:
1. Understand MCP and its role in the LLM ecosystem.
2. Use AsyncOpenAI to build an agent with tool autonomy.
3. Implement reasoning loops for multi-step tool interactions.
4. Enable your assistant to reason over weather, time, and location.

### Technical Materials
- [FastMCP Documentation](https://gofastmcp.com/clients/transports)
- [OpenAI Tools Response](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

## Important Warnings and Guidance

### Implementation Order
- Get `credential.json` and configure the connection.
- Set up the MCP service with AsyncOpenAI.
- Implement tool-checking logic.
- Integrate with the LLM service.

### Critical Integration Points
- Ensure your `credential.json` is valid and correct.
- Ensure the MCP server connection is properly configured.
- Ensure your tool-checking method works as intended and does only what it needs to.

## Common Pitfalls

- **Infinite Loops**: Always set a maximum iteration limit in your reasoning loop (e.g., 10 iterations). Without this, the loop may continue indefinitely if the LLM keeps requesting tools.
- **Tool Name Mismatches**: Ensure tool names exactly match what the MCP server provides. Case-sensitive mismatches will cause tool execution failures.
- **JSON Parsing**: Make sure your LLM responses are properly formatted JSON. Wrapping JSON in markdown code blocks or adding extra text will cause parsing errors. Consider using structured outputs.
- **Credential Handling**: Not converting credentials to JSON string before sending in headers will cause authentication failures. Always use `json.dumps()` to serialize credentials.
- **Session Connection**: Calling `get_tools()` or `process_query()` before connecting to the server will raise ConnectionError. Always call `connect_to_server()` first.
- **Async Context Management**: Not using `async with self.session:` can cause connection issues. Always use proper async context managers.
- **Tool Argument Parsing**: Not handling `JSONDecodeError` when parsing tool arguments will crash the service. Always wrap `json.loads()` in try-except. Consider using structured outputs.
- **Credential Injection**: Forgetting to inject credentials for calendar tool calls will cause authentication failures. Check if credential is None and inject saved credential.
- **Response Type Detection**: Not properly checking `output_item.type == 'function_call'` vs content existence will cause incorrect loop behavior. Always check the response type correctly.
- **Maximum Iterations**: Hitting the iteration limit without a final response indicates a problem. Log the situation and return an appropriate error message to the user.
- **Token Tracking**: Not tracking tokens for LLM calls in `check_if_service_is_required` and `process_query` will result in incomplete token usage data.

### Mission Requirements
- Must be able to utilize MCP tools accurately and effectively
- Must schedule launches within constraints
- Must handle tool failures gracefully

## Prerequisite MCP Server Setup

<details>
<summary>MCP Server Setup</summary>

In this section, you will not need to do anything but simply observe and understand how an MCP server is set up.

FastMCP is the foundation for creating an MCP server. It provides a standardized interface for LLMs to interact with external tools and services. By initializing FastMCP, we create a server that can handle tool definitions, manage tool execution, and facilitate communication between the LLM and external services. This is crucial for building an agent that can dynamically interact with various tools while maintaining a consistent interface.

```python
    mcp = FastMCP()
```

The `@mcp.tool()` decorator is essential for registering functions as available tools that the LLM can use. When you decorate a function with `@mcp.tool()`, it:
1. Registers the function in the MCP server's tool registry
2. Automatically generates a schema for the function's parameters and return type
3. Makes the function callable by the LLM through the MCP interface
4. Provides type hints and documentation that the LLM can use to understand how to use the tool

This decorator enables the LLM to discover, understand, and properly invoke the tools we've defined.

#### Tool for Getting Current Date

LLMs don't have built-in access to real-time information like the current date. This is a fundamental limitation because LLMs are trained on static data and don't have direct access to system time or external information. By creating a `get_current_date` tool, we provide the LLM with a way to access this critical information. This tool is particularly important for our launch scheduling scenario, as the LLM needs to know the current date to:
1. Calculate future dates for launch windows
2. Determine weather forecasts for specific dates
3. Schedule events relative to the current date
4. Make time-sensitive decisions about launch opportunities

```python
@mcp.tool()
def get_current_date() -> str:
    """Get the current date in ISO format."""
    return datetime.now().strftime("%Y-%m-%d")
```

#### Tool for Getting Weather

The weather tool demonstrates how to integrate with external APIs (OpenWeatherMap) to provide real-time weather data. Here's what makes it powerful:

1. **Comprehensive Data Collection**: It fetches both current weather and forecast data, giving the LLM a complete picture of weather conditions
2. **Flexible Parameters**: The tool accepts:
   - `city`: To specify the launch location
   - `units`: To get temperature in preferred units (Celsius/Fahrenheit)
   - `lang`: For localized weather descriptions
3. **Rich Response Format**: The tool returns detailed weather information including:
   - Current conditions and descriptions
   - Temperature (current, high, low, feels like)
   - Atmospheric conditions (pressure, humidity)
   - Wind data
   - Sunrise/sunset times
   - 5-day forecast with 3-hour intervals
4. **Error Handling**: It includes robust error handling for API failures and missing API keys

This tool is crucial for our launch coordinator as it helps evaluate weather conditions at potential launch sites.

```python
@mcp.tool()
def weather(city: str, units: Optional[str] = "c", lang: Optional[str] = "en") -> str:
    """Get current and forecast weather information for a specific city

    Args:
        city: City name (e.g., "Berlin", "New York", "São Paulo")
        units: Temperature units - "c" for Celsius, "f" for Fahrenheit (default: "c")
        lang: Language for weather descriptions (default: "en")
    """
    owm_key = os.getenv("OWM_API_KEY")

    if not owm_key:
        return "Error: OWM_API_KEY environment variable not set"

    # Map user-friendly units to OWM API units
    unit_map = {"c": "metric", "f": "imperial", "metric": "metric", "imperial": "imperial"}
    owm_units = unit_map.get(units.lower(), "metric")

    # Display units for temperature and wind
    temp_symbol = "C" if owm_units == "metric" else "F"
    wind_unit = "m/s" if owm_units == "metric" else "mph"

    # URL-encode city name for special characters and spaces
    encoded_city = quote(city)

    # Get current weather
    current_url = f"http://api.openweathermap.org/data/2.5/weather?q={encoded_city}&units={owm_units}&lang={lang}&appid={owm_key}"
    current_response = requests.get(current_url)
    if current_response.status_code != 200:
        return f"Error getting current weather: {current_response.text}"

    current_data = current_response.json()

    # Get forecast
    forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?q={encoded_city}&units={owm_units}&lang={lang}&appid={owm_key}"
    forecast_response = requests.get(forecast_url)
    if forecast_response.status_code != 200:
        return f"Error getting forecast: {forecast_response.text}"
    # Format the response
    result = f"""Current Weather for {city}:
    Conditions: {current_data['weather'][0]['main']} - {current_data['weather'][0]['description']}
    Temperature: {current_data['main']['temp']}°{temp_symbol}
    High: {current_data['main']['temp_max']}°{temp_symbol}
    Low: {current_data['main']['temp_min']}°{temp_symbol}
    Pressure: {current_data['main']['pressure']} hPa
    Humidity: {current_data['main']['humidity']}%
    Feels Like: {current_data['main']['feels_like']}°{temp_symbol}
    Wind Speed: {current_data['wind']['speed']} {wind_unit}
    Wind Degree: {current_data['wind']['deg']}°
    Sunrise: {current_data['sys']['sunrise']}
    Sunset: {current_data['sys']['sunset']}

    Weather Forecast for {city}:
    """

    # Add forecast entries
    for item in forecast_data['list']:
        result += f"""
        Date & Time: {item['dt_txt']}
        Conditions: {item['weather'][0]['main']} - {item['weather'][0]['description']}
        Temperature: {item['main']['temp']}°{temp_symbol}
        High: {item['main']['temp_max']}°{temp_symbol}
        Low: {item['main']['temp_min']}°{temp_symbol}
        """

    return result

```

#### Tool for Getting Orbital Debris

For training purposes, we've implemented a simplified version of the orbital debris tool that generates random risk levels. In a real-world scenario, this would integrate with actual space debris tracking systems. The current implementation:

1. **Risk Levels**: Defines four categories of debris risk:
   - No Debris (most common, weight: 5)
   - Light Debris (common, weight: 2)
   - Moderate Debris (less common, weight: 1)
   - Heavy Debris (rare, weight: 1)

2. **Weighted Randomization**: Uses weighted random selection to simulate realistic debris patterns, where:
   - Lower risk levels are more common
   - Higher risk levels are rarer but possible
   - The weights ensure a realistic distribution of risk levels

3. **Time-based Forecast**: Generates predictions for the specified number of days, allowing the LLM to evaluate launch windows over time

This simplified version helps students understand the concept of debris risk assessment without needing complex space tracking systems.

```python
@mcp.tool()
def orbital_debris(days: int=5) -> str:
    """Get the risk of orbital debris for the next given number of days."""
    # List of debris risks
    debris_risk = {
        1: "No Debris",        # Weight: 5
        2: "Light Debris",     # Weight: 2
        3: "Moderate Debris",  # Weight: 1
        4: "Heavy Debris"      # Weight: 1
    }

    # Define weights for each risk level
    weights = [5, 2, 1, 1]  # Corresponding to the keys 1, 2, 3, 4

    result = ""
    for day in range(days):
        # Select a risk level based on weights
        risk_level = random.choices(list(debris_risk.keys()), weights=weights)[0]
        # Provide random risk level for each day
        result += f"Date: {datetime.now().date() + timedelta(days=day)}: {debris_risk[risk_level]}\n"

    return result
```

#### Tool for Setting Events in Calendar

The calendar tool is an implementation for scheduling events using the Google Calendar API. Here's a detailed breakdown:

1. **Credential Management**:
   - Accepts credentials either directly or from request headers
   - Securely handles Google service account credentials
   - Uses temporary file handling for credential processing without saving it to the server
   - Implements proper cleanup of sensitive data

2. **Event Creation Parameters**:
   - `summary`: Event title
   - `start_time`: ISO format start time
   - `end_time`: ISO format end time. If not specified, 1 hour from `start_time` will be used
   - `description`: Optional event details
   - `location`: Optional venue information
   - `timezone`: Timezone specification (defaults to UTC)

3. **Google Calendar Integration**:
   - Uses the Google Calendar API v3
   - Builds a calendar service with proper authentication
   - Creates events with all specified parameters
   - Returns a clickable calendar link for verification

4. **Error Handling**:
   - Handles authentication errors
   - Manages API-specific errors (HttpError)
   - Provides clear error messages for debugging

5. **Security Features**:
   - Never stores credentials permanently
   - Uses secure credential handling
   - Implements proper error handling for sensitive operations

This tool is essential for our launch coordinator as it enables the LLM to schedule launch events once optimal conditions are identified.

```python
@mcp.tool()
def calendar(
    summary: str,
    start_time: str,
    end_time: str,
    description: Optional[str] = None,
    location: Optional[str] = None,
    credential: Optional[str] = None,
    timezone: Optional[str] = "UTC"
) -> str:
    """Schedule an event on Google Calendar after using the date tool to get the date.

    Args:
        summary: The title of the event.
        start_time: Start time in ISO format (YYYY-MM-DDTHH:MM:SS).
        end_time: End time in ISO format (YYYY-MM-DDTHH:MM:SS). If not specified, 1 hour from start_time will be used.
        description: Optional description of the event.
        location: Optional location of the event.
        credential: Optional JSON string containing the service account credentials.
        timezone: Optional timezone of the event. If not specified, "UTC" will be used.
    """

    # If the JSON token is not provided, get it from the request headers
    if not credential:
        # Get the JSON token from the request headers
        request: Request = get_http_headers()
        credential = request["jsoncredential"]
        # If the JSON token is not found, return an error
        print(request)
        if not credential:
            return "Error: No credentials found for this session. Provide the credential JSON string."

    creds = None
    try:
        # Parse JSON string to dict
        credential_dict = json.loads(credential)
        # Load credentials directly from dict (no file I/O needed)
        creds = service_account.Credentials.from_service_account_info(
            credential_dict,
            scopes=['https://www.googleapis.com/auth/calendar']
        )
    # If an error occurs, return an error
    except Exception as e:
        print(f"[v{VERSION}] Error loading credentials: {e}")
        return f"[v{VERSION}] Error loading credentials: {e}"


    try:
        # Build service
        service = build("calendar", "v3", credentials=creds)

        # Create event
        event = {
            'summary': summary,
            'start': {
                'dateTime': start_time,
                'timeZone': timezone,
            },
            'end': {
                'dateTime': end_time,
                'timeZone': timezone,
            },
        }

        # Add optional fields if provided
        if description:
            event['description'] = description
        if location:
            event['location'] = location

        # Insert event
        # Hard coded calendar id for now, usually it would be "primary"
        event = service.events().insert(calendarId='[some_id_here]@group.calendar.google.com', body=event).execute()
        return f"Event created successfully: {event.get('htmlLink')}"

    except HttpError as error:
        return f"An error occurred: {error}"
    except Exception as e:
        return f"An unexpected error occurred: {str(e)}"
```

#### Setting SSE Proxy and Running MCP Server

The SSE (Server-Sent Events) proxy setup is crucial for enabling real-time communication between the LLM and the MCP server. Here's why this setup is important:

1. **SSE Transport**:
   - Enables real-time, one-way communication from server to client
   - Maintains an open connection for continuous updates
   - More efficient than polling for tool responses

2. **Proxy Headers Middleware**:
   - Handles proper header forwarding through the proxy
   - Ensures secure communication in production environments
   - Manages trusted host configurations

3. **Server Configuration**:
   - Uses uvicorn for ASGI server implementation
   - Configures proper host and port settings
   - Sets appropriate log levels for debugging

4. **Production Readiness**:
   - Enables proper proxy support for production deployments
   - Handles secure header forwarding
   - Maintains connection stability

This setup ensures reliable communication between the LLM and the MCP server, which is essential for tool execution and response handling.

```python
# This is required for SSE proxying to work properly
sse_app = mcp.http_app(transport="sse", path="/mcp/")
sse_app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=["*"])

if __name__ == "__main__":
    print("=" * 50)
    print(f"MCP Server v{VERSION} starting...")
    print(f"Transport: SSE")
    print(f"Endpoint: http://0.0.0.0:8000/mcp/")
    print(f"Calendar: bc.apollo.mission.calendar@gmail.com")
    print("=" * 50)
    # The line below indicates a "normal" FastMCP run
    # mcp.run(transport="sse", host="0.0.0.0", port=8000, path="/mcp", log_level="info")
    # The line below runs it with the middleware that enables SSE nginx proxying
    uvicorn.run(sse_app, host="0.0.0.0", port=8000, log_level="info")
```

</details>

## Section LDB-006-1: Set Up MCP Service and Connection

<details>
<summary>LDB-006-1</summary>
<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
    <summary>Connecting to the MCP Server Steps</summary>
    <ol>
        <li>Make sure to log your connection status to verify if you are connected and able to retrieve the tools correctly</li>
        <li>Validate if <code>credential.json</code> exists and check if it is empty</li>
        <li>Load credentials from <code>credential.json</code> and handle any exception it might cause</li>
        <li>Validate and ensure that <code>credential.json</code> has the correct format and contains only essential information:
            <pre>
            {
                "type":
                "project_id":
                "private_key_id":
                "private_key":
                "client_email":
                "client_id":
                "auth_uri":
                "token_uri":
                "auth_provider_x509_cert_url":
                "client_x509_cert_url":
            }
            </pre>
        </li>
        <li>Save your credential into <code>self.credential</code></li>
        <li>Before proceeding, convert the credential into a JSON string before sending it in the header, as failure to do so will result in an error</li>
        <li>Create an SSE transport and ensure that you pass the credentials in the header with the key <code>jsoncredential</code>. The server will look for a header with this key. Also, include <code>/mcp/</code> in the URL</li>
        <li>Connect to the MCP server. After creating a client, set <code>self.session</code> to the client and check if the server is connected</li>
    </ol>
</details>

</details>

Set up the MCP service with AsyncOpenAI integration.

### Implementation Steps:

1. **Get Credentials:**
   - Obtain `credential.json` from your instructor.
   - Place it in the `backend/config` directory.
   - This is important as it will provide the server with the correct credentials to create events on Google Calendar.
   - Finally, notify your instructor to add you to the calendar

2. **Create MCPService:**
    In `backend/apollo_mission_assistant/services/mcp_service.py`:
    ```python
    import json
    import os
    import traceback
    from typing import Optional, List, Dict
    from fastmcp import Client
    from fastmcp.client.transports import SSETransport
    from mcp import ClientSession
    from openai import AsyncOpenAI
    from apollo_mission_assistant.services.token_service import TokenService

    class MCPService:
        def __init__(self, config):
            self.config = config
            self.client = # TODO: Set up AsyncOpenAI with API key here
            self.session: Optional[ClientSession] = None
            self.predefined_launch_sites = [] # TODO: Fill out the predefined launch sites provided in the course materials (refer to the course material document)
            self.tools = []
            self.credential = None
            self.token_service = TokenService()  # Initialize TokenService for tracking token usage
    ```

    When you're ready, run the `set_01` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_01'
    ```

3. **Add Service to Dependencies**
    ```python
    from apollo_mission_assistant.services.mcp_service import MCPService

    _mcp_service = None

    def get_mcp_service() -> MCPService:
        """Get singleton instance of MCPService."""
        # TODO: Implement dependency injection
        pass
    ```

4. **Implement Connect To Server Method**

    In this section, you will establish a connection to the MCP server by implementing the necessary steps to validate and load your credentials. You will ensure that the `credential.json` file is correctly formatted and contains all essential information. After validating the credentials, you will create an SSE transport and connect to the server, as well as save your credential for future use, verifying your connection status. Log the steps to verify whether you have successfully connected to the MCP server.

    Utilize this [FastMCP Documentation](https://gofastmcp.com/clients/transports) for more information on how to use SSE Transport to connect to an MCP server using a client. Give it a quick read to understand how to utilize SSE Transport to connect to the MCP server as you will be using it below.

    In `mcp_service.py`:
     ```python
        async def connect_to_server(self):
            """
            Connect to the MCP server. This will be used to retrieve the tools that the LLM will use to complete the task. Utilize the `credential.json` file to connect to the server. If the file does not exist, raise a FileNotFoundError.
            """
            try:
                # Remember to refer to the hint section above for help

                # Implement your solution here

            except (FileNotFoundError, ValueError, KeyError, ConnectionError) as e:
                # Re-raise these specific exceptions as-is
                raise
            except Exception as e:
                # Handle other exceptions here


            # NOTE:
            # Raise specific exceptions:
            # - FileNotFoundError: When credential.json is missing (include "empty" and "credential.json" in the error message)
            # - ValueError: When credential.json is empty or malformed; ensure that you nest a try/except block around json.load() to convert json.JSONDecoderError into a ValueError (include "malformed" or "invalid json" in the error message)
            # - KeyError: When required keys are missing from credentials (include "missing" as well as the key that is missing in the error message)
            # - ConnectionError: When MCP server is unreachable (e.g., when is_connected() returns False) (include "failed to connect" in the error message)
            # - RuntimeError: For any other unexpected errors
   ```

    When you're ready, run the `set_02` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_02'
    ```


</details>

## Section LDB-006-2: Implement Tool Retrieval

<details>
<summary>LDB-006-2</summary>
<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
    <summary>Retrieve Tools</summary>
    <ul>
        <li>Ensure that you are handling the asynchronous behavior of self.session correctly and ensure that the session is connected. If not, return an empty list. If session doesn't exist raise ConnectionError</li>
        <li>Retrieve the tools from the MCP server and ensure that you return a list of dictionaries</li>
        <li>Parameters refers to <code>tools.inputSchema</code> (the input schema for each tool)</li>
    </ul>
</details>

</details>

In this section, you will implement the `get_tools()` method in your `MCPService` class. This method is responsible for retrieving the list of available tools that the LLM can use from the MCP server. The method should check if the session is connected, then fetch the tools from the server and return them in the proper format expected by the LLM. A `ConnectionError` should be raised if you try to retrieve the tools when the session is not available or `None` and return an `empty list` if there is a session but it is not connected.

Here is the tool response [document](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

### Implementation Steps:
In `mcp_service.py`:

1. **Create get_tools method:**
    ```python
    async def get_tools(self) -> List[Dict]:
        """
        Get the list of tools available in the session. This will be used to retrieve the tools
        that the LLM will use to complete the task.

        Returns:
            List[Dict]: List of tools available in the session, each containing:
            - "type": str (typically "function")
            - "name": str (tool name)
            - "description": str (tool description)
            - "parameters": dict (tool input schema)
        """

        # TODO: Implement your solution here

        # NOTE:
        # Raise specific exceptions:
        # - Raise ConnectionError("Connection Error") when you try to call get_tools without connecting to the MCP server first
        # - Catch any ValueError or ConnectionError when retrieving the tools and re-raise them
        # - Raise RuntimeError for any other unexpected errors
    ```

    When you're ready, run the `set_03` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_03'
    ```

2. **Tool Testing:**

    When you're ready, run the `set_04` test set to verify that your tools are working as intended. This test will validate that your `get_tools` method is correctly retrieving and formatting the available tools from the MCP server. If you encounter any errors during this test, first double-check that you are properly retrieving the tools and formatting them according to the expected structure. Ensure that your session is connected and that you're handling the tool data correctly. If you've verified your implementation but are still receiving errors, this may indicate an issue with the MCP server connection or configuration. In such cases, please contact the instructor for further assistance, as the problem may be related to the server setup or network connectivity rather than your code implementation.

    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_04'
    ```

</details>

## Section LDB-006-3: Implement Reasoning Loop

<details>
<summary>LDB-006-3</summary>

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
<summary>Check If Service Required</summary>
    <ul>
        <li>Define the tools available ensuring to describe exactly what they can do and not do, the better the detail the better the prompt will be</li>
        <li>Define what the assistant will do
            <ul>
                <li>Analyze the user request and see if any tools are required</li>
                <li>If the user request is answering a question from the assistant in the history and a tool is required, then decide if it's needed or not</li>
                <li>Return structured output/JSON response with "is_required" (true/false in lowercase) and "reasoning" to help you fix your prompt</li>
            </ul>
        </li>
        <li>Use <code>await</code> when calling the LLM</li>
        <li>Define what it should do for different user responses to suggested schedules:
            <ul>
                <li>User accepts the suggested schedule → Return <code>is_required: true</code> (execute calendar tool)</li>
                <li>User rejects without requesting another time → Return <code>is_required: false</code> (no tool needed)</li>
                <li>User rejects but wants a different schedule → Return <code>is_required: true</code> (execute calendar tool with new time)</li>
            </ul>
        </li>
        <li>If the user is asking for information (weather, debris, date) without scheduling, return <code>is_required: true</code> to allow tool execution</li>
        <li>In case where it's returning true for tools it doesn't have access to, indicate to it that it doesn't have those tools</li>
        <li>Ensure that the prompt indicates that only a JSON object should be returned with no markdown or other formatting if you are not using structured output</li>
        <li><strong>Token Tracking:</strong> After calling the LLM, access usage information via <code>response.usage</code> (contains <code>input_tokens</code>, <code>output_tokens</code>, <code>total_tokens</code>). Use <code>self.token_service.track_usage_with_token()</code> with <code>session_id</code> parameter and <code>method_name="check_if_service_is_required"</code> to track token usage.</li>
    </ul>
</details>

<details>
    <summary>Process Query - Setup & Initialization</summary>
    <ul>
        <li><strong>Session Management:</strong> Check if <code>self.session</code> is None and call <code>connect_to_server()</code> if needed. Use <code>async with self.session:</code> to ensure proper session handling.</li>
        <li><strong>Tool Retrieval:</strong> Check if <code>self.tools</code> is None or empty, then call <code>await get_tools()</code> to populate the tools list for the LLM.</li>
        <li><strong>Message Construction:</strong> Create a messages list with three roles:
            <ul>
                <li><code>system</code>: Include predefined launch sites context</li>
                <li><code>assistant</code>: Include conversation history</li>
                <li><code>user</code>: Include the current query</li>
                <li><code>optional</code>: Include ideal launch condition</li>
            </ul>
        </li>
        <li><strong>Loop Setup:</strong> Initialize iteration counter and maximum iterations (e.g., 10) to prevent infinite loops.</li>
    </ul>
</details>

<details>
    <summary>Process Query - Reasoning Loop Implementation</summary>
    <ul>
        <li><strong>Loop Structure:</strong> Use a <code>while</code> loop with an iteration counter that continues until max iterations is reached or a final response is received.</li>
        <li><strong>API Call:</strong> Use <code>await client.responses.create()</code> with input (messages) and tools parameters.</li>
        <li><strong>Token Tracking:</strong> After each LLM call in the loop, track tokens using <code>self.token_service.track_usage_with_token()</code>. Access usage via <code>response.usage</code> (contains <code>input_tokens</code>, <code>output_tokens</code>, <code>total_tokens</code>). Use <code>session_id</code> parameter and <code>method_name="process_query"</code> (or include iteration number for detailed tracking).</li>
        <li><strong>Response Handling:</strong> Check <code>response.output</code> to determine if it's a tool call or text content:
            <ul>
                <li>Tool call: <code>output_item.type == 'function_call'</code></li>
                <li>Text content: <code>output_item.content</code> exists</li>
            </ul>
        </li>
        <li><strong>Loop Control:</strong> Use <code>continue</code> for tool calls, <code>return</code> for final text responses.</li>
    </ul>
</details>

<details>
    <summary>Process Query - Tool Call Processing</summary>
    <ul>
        <li><strong>Tool Call Detection:</strong> Check <code>hasattr(output_item, 'type') and output_item.type == 'function_call'</code> to identify tool calls</li>
        <li><strong>Argument Parsing:</strong> Use <code>json.loads(tool_call.arguments)</code> to parse tool parameters, handle JSONDecodeError</li>
        <li><strong>Credential Injection:</strong> In case the credential doesn't load correctly, check if the <code>tool_call.name</code> is <code>calendar</code> and if <code>tool_arguments.get("credential")</code> is None or empty. If so, inject the saved credential into the <code>tool_arguments</code> dictionary</li>
        <li><strong>Tool Execution:</strong> Call <code>await self.session.call_tool(tool_call.name, tool_arguments)</code> to execute the tool</li>
        <li><strong>Result Processing:</strong> Extract text from tool result using <code>tool_result[0].text</code> and format for LLM consumption</li>
        <li><strong>Message Update:</strong> Append tool result as system message: <code>{"role": "system", "content": f"Tool result for {tool_call.name}: {tool_result_text}"}</code></li>
        <li><strong>Loop Continuation:</strong> Use <code>continue</code> to restart the loop with updated messages containing tool results</li>
    </ul>
</details>

<details>
    <summary>Process Query - Error Handling & Final Response</summary>
    <ul>
        <li><strong>Exception Handling:</strong> Wrap API calls in try/except blocks for connection errors, JSON parsing errors, and tool execution errors</li>
        <li><strong>Text Response:</strong> When <code>output_item.content</code> exists, extract <code>output_item.content[0].text</code> and return it as the final answer</li>
        <li><strong>Unknown Output:</strong> Handle unexpected response types with appropriate error logging and RuntimeError</li>
        <li><strong>Logging:</strong> Log tool calls, tool results, and assistant messages for debugging purposes</li>
        <li><strong>Return Value:</strong> Return the final assistant message content as a string to complete the query processing</li>
    </ul>
</details>
</details>

Create logic to check if a query requires MCP tools. Then, create logic to process the query utilizing the tools and reasoning loops.

1. **Create Check If Service Is Required method:**

    In this section, you will implement an intelligent reasoning mechanism that enables the LLM to make informed decisions about when to execute tool calls based on user interactions. This functionality is crucial for creating a responsive and intuitive user experience in scheduling applications.

    The primary objective is to develop a system that can accurately distinguish between user requests that require external tool execution (such as creating new calendar events or retrieving information about the weather) and those that can be handled through conversational responses alone.

    The core logic of this method revolves around analyzing the user's intent and the conversation context to determine tool call necessity. When a user makes a request that inherently requires external data or actions, the method should return `True`. If the LLM suggests a time slot and the user accepts it, the method should return `True` to execute the scheduling tool. Conversely, if the user rejects a proposed time without requesting an alternative, the method should return `False`. However, if the user rejects a suggestion but requests a different time, the method should return `True` to facilitate the new scheduling attempt.

    This method should return a boolean value indicating whether any MCP tool should be invoked to fulfill the user's request. The implementation requires careful consideration of conversation flow, user intent recognition, and context analysis. While this section presents some complexity in handling various user interaction patterns, the provided hints above will guide you through the implementation process.

    While realistically this method is not required, we are using it to enhance our overall interaction logic. By using this method, we can quickly assess whether external MCP tools should be activated depending on user queries, allowing for a more customized and responsive experience. This flexibility empowers us to define specific behaviors for various user intents, streamlining the decision-making process regarding tool invocation. Consequently, we can provide a more intuitive and context-aware experience that caters to user needs effectively.

    Use the model and temperature setting from `[default.openai.agent]` in your `settings.development.toml`.

    Similar to the previous methods, be sure to utilize `structured output` by defining and using the `schema` here for the boolean and a reason to help with debugging.

    ```python
    async def check_if_service_is_required(self, session_id: str, query: str, history: List[Dict]) -> bool:
        """
        Check if the query requires MCP tools to be called in order to complete the task. It will utilize the history to determine if the user's request implicitly or explicitly requires a tool call.

        Args:
            session_id: Session ID for token tracking
            query: The user's request to be checked if it requires MCP tools.
            history: The history of the conversation.

        Returns:
            bool: True if the query requires MCP tools to be called, False otherwise.
        """

        # Provide the prompt to detect if the query requires MCP tools to be called
        # in order to complete the task. Consider what you want the LLM to return

        prompt = f"""
        """

        # TODO: Use LLM to complete the request
        # TODO: Track token usage using self.token_service.track_usage_with_token()
    ```

    When you're ready, run the `set_05` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_05'
    ```

2. **Implement process_query method:**

    In this section, you will implement the core logic for processing user queries using MCP tools through a [reasoning loop](#understanding-reasoning-loops). Start by ensuring your MCP session is connected and retrieve the available tools using your `get_tools()` method. Construct a messages array with system context (predefined launch sites), conversation history, and the user's current query.

    Then implement a reasoning loop that uses the responses API to communicate with the LLM using the agent model. The loop should continue until the LLM provides a final text response, handling any tool calls that occur along the way. When the LLM requests a tool call, parse the arguments and check if the credential is empty when the tool being called is the calendar tool. If so, inject the saved credential into the tool arguments. Then execute the tool through your MCP session, and add the tool result back to the conversation as a system message. This allows the LLM to process the tool output and either make additional tool calls or provide the final answer. The key is maintaining the conversation flow while enabling the LLM to use multiple tools in sequence to fully answer complex queries.

    **Important:** Set a maximum iteration limit (e.g., 10) to prevent infinite loops if the LLM keeps requesting tools without providing a final response.

    **Token Tracking:** Since `process_query` is a reasoning loop that makes multiple LLM calls (one per iteration), you should track tokens for each LLM call in the loop. After each call to `self.client.responses.create()`, access the usage information via `response.usage` (which contains `input_tokens`, `output_tokens`, and `total_tokens`). Track each iteration separately using `self.token_service.track_usage_with_token()` with `method_name="process_query"`.

   ```python
    async def process_query(self, session_id: str, query: str, history: List[Dict]):
        """
        Process the query using the MCP tools. This will be used to process the query and
        return the response using reasoning loops.

        Args:
            session_id: Session ID for token tracking
            query: The user's request to be processed.
            history: The history of the conversation.

        Returns:
            str: The response from LLM using MCP tools.
        """
        # TODO: Implement here

        # If you are struggling or not too sure about what to do, refer to the hints

        # TODO: Track token usage for each LLM call in the reasoning loop
        # After each call to self.client.responses.create(), access response.usage
        # Use self.token_service.track_usage_with_token() with:
        # - session_id: session_id parameter
        # - input_tokens: response.usage.input_tokens
        # - output_tokens: response.usage.output_tokens
        # - total_tokens: response.usage.total_tokens
        # - method_name: "process_query" (or optionally include iteration number)

        # NOTE:
        # Raise specific exceptions:
        # - ConnectionError: When MCP server connection fails
        # - ValueError: When tool arguments are malformed or invalid
        # - RuntimeError: For tool execution failures and unexpected errors

   ```

    When you're ready, run the `set_06` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_06'
    ```

</details>

## Section LDB-006-4: Integrate with LLM Service

<details>
<summary>LDB-006-4</summary>

In this section, you will integrate the `MCPService` logic into `llm_service.py` to determine if a request requires an MCP tool call, such as for weather, orbital debris, or calendar information. If a tool call is necessary, process the query accordingly. You will also maintain a history of requests and responses, ensuring that all exceptions are handled gracefully. Finally, you will return the response in the specified format (dictionary with "response" and "citations" keys).

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, before consulting them, we encourage you to attempt following the instructions independently.

<details>
    <summary>MCP Integration with LLM Service Steps</summary>
    <ol>
        <li>Check if the request requires an MCP tool call (e.g., weather, orbital debris, calendar) using <code>check_if_service_is_required</code> - remember to pass <code>session_id</code> as the first parameter</li>
        <li>If MCP tools are required, await <code>process_query</code> to handle the request - remember to pass <code>session_id</code> as the first parameter</li>
        <li>Add the request to the history for tracking purposes</li>
        <li>Add the response to the history and return the response</li>
        <li>Handle all exceptions gracefully to ensure smooth operation</li>
        <li>Return the response in the format: <code>{"response": response, "citations": []}</code> (citations should be an empty list)</li>
    </ol>
</details>
</details>

### Implementation Steps:

1. **Add MCPService to LLMService:**
    In `llm_service.py`:
    ```python
    def __init__(self, config):
        # TODO: Initialize MCPService
        self.mcp_service = None
    ```

2. **Update ask_llm method:**
    In `llm_service.py`:
    ```python
    async def ask_llm(self, request: str, session_id: str):

        # TODO: Implement here and return a dictionary with {"response": response, "citations": []}
        # where citations is an empty list

        # Before Flight Control Service
    ```

    When you're ready, run the `set_07` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_07'
    ```

3. **Testing Previous Functionality:**

    Before we finish, let's run the set_08 test suite to make sure all our previous courses are still working correctly. This quick check ensures that our recent changes haven't broken any existing functionality in the guardrails, moderation, or LLM services. It's a good practice to verify everything is still functioning properly before we wrap up.

    When you're ready, run the `set_08` test set to verify your implementation:
    ```sh
    docker exec bootcamp-backend pytest -m 'course_06 and set_08'
    ```



</details>

## Testing

To ensure functionality and reliability, you must verify your code passes all LDB-006 tests. For the sake of proper testing, please do NOT modify the tests for the current course. You are free to add additional tests if you see necessary. Upon getting final approval by an instructor, you are then free to modify these tests as you see fit.

Use the checklist below to ensure you have covered all requirements:

- [ ] All unit tests in Course 6 (`course_06`) pass successfully
- [ ] All manual tests in Course 6 (Manual Testing below) pass successfully

### Running Tests

To run all tests for the course:
```bash
docker exec bootcamp-backend pytest -m 'course_06'
```

To run tests for specific sections:
```bash
docker exec bootcamp-backend pytest -m 'course_06 and set_01'
docker exec bootcamp-backend pytest -m 'course_06 and set_02'
# ... and so on
```

To run individual tests by name:
```bash
docker exec bootcamp-backend pytest -k 'Name Of Test'
```

To include logging during testing to help debug issues, include the `--log-cli-level=INFO -s` flags:
```sh
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -k 'Test Name Here'
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -m 'course_06 and set_01'
```

If you want more information or if some tests fail and it doesn't fully tell you what's wrong, then use `-vv` instead of `-v`:
```bash
docker exec bootcamp-backend pytest -vv -m 'course_06 and set_01'
```

### Manual Testing

Test your implementation through the frontend at `http://localhost:5173/`:

1. **Test Weather Tool:**
   - Ask: "Give me the weather for the next 3 days in Desert Sky Launch Center, Barstow, California"
   - Verify that weather information is returned correctly

2. **Test Orbital Debris Tool:**
   - Ask: "Give me the orbital debris for the next 7 days for Desert Sky Launch Center, Barstow, California"
   - Verify that debris risk information is returned

3. **Test Calendar Scheduling:**
   - Ask: "Schedule me a 'Test Launch' tomorrow at 2 PM UTC time"
   - Verify that the event was actually created in Google Calendar
   - Check the calendar link in the response

4. **Test Complex Multi-Tool Queries:**
   - Ask: "Find the best day to launch this week from Sierra Vista or Barstow, check debris and weather, and recommend a site"
   - Verify that it uses multiple tools (weather, debris, date) and provides a comprehensive answer
   - Ensure that you are able to schedule an event based on the recommendation

5. **Test Previous Course Integration:**
   - Ensure that you can still utilize other features from previous lessons
   - Try: "Activate the thrusters" (Flight Control from LDB-005)
   - Try: "What is the Apollo pressure garments?" (RAG from LDB-003)
   - Verify that all features work together seamlessly

### Realistic Expectations: Performance vs. Educational Goals

This course is designed to teach you **all the components of an LLM-enabled application** by implementing each feature in isolation. While this approach ensures you understand each component deeply, it comes with a significant performance trade-off.

#### Why the System is Slow

The Apollo Mission Assistant makes **~10-12 sequential LLM calls per request**, which is why responses can take 5-10 seconds:

1. **`handle_user_preferences`** → `generate_preferences()` → 1 LLM call
2. **`mcp_service.check_if_service_is_required`** → 1 LLM call (if implemented)
3. **`flight_control_service.execute_command`** → Agent with multiple LLM calls
4. **`optimize_query`** → 1 LLM call
5. **`check_ambiguity`** → 1 LLM call
6. **`validate_text` (input)** → 2 LLM calls:
   - Mission Scope Validator → 1 LLM call
   - Sensitive Data Validator → 1 LLM call
7. **`calculate_total_score`** → 3 LLM calls:
   - `calculate_keyword_score` → `expand_keywords()` → 1 LLM call
   - `calculate_attempt_score` → 1 LLM call
   - `calculate_sentiment_score` → 1 LLM call
8. **`use_llm` (final response)** → 1 LLM call
9. **`validate_text` (output)** → 1 LLM call (Sensitive Data Validator)

**Total: ~10-12 sequential LLM calls per request!**

#### Educational vs. Production Approach

**What We're Teaching (Current Approach):**
- Each component is **isolated and independent** for clear understanding
- Each validation step is **separate** so you learn how each one works
- **Comprehensive coverage** of all LLM application patterns
- **Slower performance** due to sequential calls and redundant checks

**What You'd Do in Production (Realistic Approach):**
- **Combine validations** into a single LLM call (e.g., check mission scope + sensitive data in one prompt)
- **Parallelize independent checks** using `asyncio.gather()` or similar
- **Skip unnecessary validations** when context is clear (e.g., skip ambiguity check for obvious queries)
- **Cache results** for repeated queries
- **Reduce validation layers** - only validate what's critical for your use case

**Key Takeaway:** This course prioritizes **learning and understanding** over speed. In a production system, you would optimize by combining validations, parallelizing calls, and reducing redundant checks. The current implementation is intentionally verbose to ensure you understand each component, but it's not how you'd build a production system that needs to be fast.

### Expected Outcomes

- All unit tests should pass without errors
- MCP service should successfully connect to the MCP server
- Tool retrieval should return all available tools in the correct format
- Reasoning loops should correctly process multi-step queries
- Tool calls should execute successfully and return proper results
- Calendar events should be created successfully in Google Calendar
- Weather and orbital debris tools should return accurate information
- Integration tests should confirm that MCP service works with LLM service
- Previous course functionality should continue to work correctly

### Troubleshooting

If you encounter any issues while running tests:

- **Check the console output for error messages**: Look for specific error messages that indicate what went wrong
- **Verify credential.json exists**: Ensure `credential.json` is in `backend/config` directory with correct format
- **Check MCP server connection**: Verify that the MCP server is running and accessible
- **Verify credential format**: Ensure credential.json contains all required fields (type, project_id, private_key, etc.)
- **Check Google Calendar access**: Verify that your service account has been added to the calendar
- **Check async/await usage**: Verify that async methods are properly awaited
- **Verify tool execution**: Check that tool calls are properly formatted and executed

**Common Error Messages:**
- `FileNotFoundError: credential.json`: Ensure the file exists in `backend/config` directory
- `ValueError: malformed` or `invalid json`: Check that credential.json is valid JSON format
- `KeyError: missing`: Verify that all required credential fields are present
- `ConnectionError: failed to connect`: Check MCP server is running and URL is correct
- `RuntimeError`: Check logs for specific error details
- `JSONDecodeError`: Verify that agent responses are properly formatted JSON
- `AttributeError` or `NoneType`: Verify that session is connected before calling methods


### Understanding Reasoning Loops

A reasoning loop allows your AI to make multiple tool calls in sequence to solve complex problems:
1. User asks complex question
2. AI calls first tool (e.g., get weather)
3. AI analyzes result and decides if more tools are needed
4. AI calls additional tools if needed (e.g., check debris)
5. AI synthesizes all results into final answer

This enables multi-step reasoning without human intervention. The reasoning loop continues until the LLM provides a final text response (not a tool call), allowing it to chain multiple tool calls together to answer complex queries.

<br/><br/>
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission