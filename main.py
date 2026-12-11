import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import get_weather, convert_currency

load_dotenv()

# Initialize Gemini
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"  # or "gemini-3.5-turbo" for a more capable model   


# --------------------------------
# TOOL DEFINITIONS FOR GEMINI
# --------------------------------

weather_declaration = types.FunctionDeclaration(
    name="get_weather",
    description="Get current weather information for a city.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "city": types.Schema(
                type=types.Type.STRING,
                description="Name of the city"
            )
        },
        required=["city"]
    )
)

currency_declaration = types.FunctionDeclaration(
    name="convert_currency",
    description="Convert an amount from one currency to another.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "amount": types.Schema(
                type=types.Type.NUMBER,
                description="Amount to convert"
            ),
            "from_currency": types.Schema(
                type=types.Type.STRING,
                description="Source currency code, e.g. USD"
            ),
            "to_currency": types.Schema(
                type=types.Type.STRING,
                description="Target currency code, e.g. INR"
            )
        },
        required=[
            "amount",
            "from_currency",
            "to_currency"
        ]
    )
)

agent_tools = types.Tool(
    function_declarations=[
        weather_declaration,
        currency_declaration
    ]
)


# --------------------------------
# TOOL EXECUTION
# --------------------------------

def execute_tool(name, args):

    print(f"\n[AGENT] Executing tool: {name}")
    print(f"[AGENT] Extracted parameters: {args}")

    if name == "get_weather":
        return get_weather(**args)

    elif name == "convert_currency":
        return convert_currency(**args)

    return {"error": "Unknown tool requested."}


# --------------------------------
# AI AGENT
# --------------------------------

def ai_agent(user_input):

    system_instruction = """
    You are an intelligent AI agent.

    You have access to exactly TWO tools:

    1. get_weather(city)
       Gets current weather of a city.

    2. convert_currency(amount, from_currency, to_currency)
       Converts currencies.

    YOUR WORKFLOW:

    STEP 1:
    Understand the user's request.

    STEP 2:
    Decide whether the request can be completed
    using one of your available tools.

    STEP 3:
    If YES:
      - Identify the correct tool.
      - Extract all required parameters.
      - Call the appropriate tool.
      - Use the actual tool output to answer.

    STEP 4:
    If NO:
      - Do not call any tool.
      - Explain that the requested task is not
        supported by the available tools.

    STEP 5:
    If required parameters are missing:
      - Ask the user for clarification.
      - Do not invent missing information.

    IMPORTANT:
    Never fabricate weather or exchange rates.
    Never claim a tool was executed if it was not.
    Never call a tool for unrelated requests.
    """

    contents = [user_input]

    try:
        # Initial Gemini decision
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                tools=[agent_tools],
                temperature=0.1
            )
        )

        # Handle tool calls
        for iteration in range(5):

            function_calls = response.function_calls or []

            if not function_calls:
                return response.text or "I could not generate a response."

            # Preserve Gemini's response in conversation history
            contents.append(response.candidates[0].content)

            # Execute selected tools
            for call in function_calls:

                result = execute_tool(
                    call.name,
                    dict(call.args)
                )

                # Send actual API result back to Gemini
                contents.append(
                    types.Part.from_function_response(
                        name=call.name,
                        response={
                            "result": result
                        }
                    )
                )

            # Gemini generates final response
            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=[agent_tools],
                    temperature=0.1
                )
            )

        return "Maximum tool execution limit reached."

    except Exception as e:
        return f"Agent Error: {str(e)}"


# --------------------------------
# CHAT INTERFACE
# --------------------------------

if __name__ == "__main__":

    print("=" * 50)
    print("       GEMINI AI TOOL AGENT")
    print("=" * 50)

    print("Available tools:")
    print("1. Weather Information")
    print("2. Currency Converter")
    print("Type 'exit' to quit.")

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("Agent: Goodbye!")
            break

        if not user_input:
            continue

        answer = ai_agent(user_input)

        print("\nAgent:", answer)