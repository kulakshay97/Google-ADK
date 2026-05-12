import asyncio
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types
from tools import get_weather

# ============================================================
# Agent Definition
# This is ALL that's needed for `adk web` to work.
# ============================================================
AGENT_MODEL = "gemini-2.5-flash"

root_agent = Agent(
    name="weather_agent_v1",
    model=AGENT_MODEL,
    description="Provides weather information for specific cities.",
    instruction="You are a helpful weather assistant. "
                "When the user asks for the weather in a specific city, "
                "use the 'get_weather' tool to find the information. "
                "If the tool returns an error, inform the user politely. "
                "If the tool is successful, present the weather report clearly.",
    tools=[get_weather],
)

# ============================================================
# Standalone Script Mode (only runs when executed directly)
# This does NOT run when loaded by `adk web`.
# ============================================================
if __name__ == "__main__":
    session_service = InMemorySessionService()

    APP_NAME = "weather_tutorial_app"
    USER_ID = "user_1"
    SESSION_ID = "session_001"

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    async def call_agent_async(query: str):
        """Sends a query to the agent and prints the final response."""
        print(f"\n>>> User Query: {query}")
        content = types.Content(role='user', parts=[types.Part(text=query)])

        final_response_text = "Agent did not produce a final response."

        async for event in runner.run_async(
            user_id=USER_ID, session_id=SESSION_ID, new_message=content
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    final_response_text = event.content.parts[0].text
                elif event.actions and event.actions.escalate:
                    final_response_text = f"Agent escalated: {event.error_message or 'No specific message.'}"
                break

        print(f"<<< Agent Response: {final_response_text}")

    async def main():
        # Create session (await is fine here - we're inside an async function)
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=SESSION_ID,
        )
        print(f"Session created: App='{APP_NAME}', User='{USER_ID}', Session='{SESSION_ID}'")

        await call_agent_async("What is the weather like in London?")
        await call_agent_async("How about Paris?")
        await call_agent_async("Tell me the weather in New York")

    # asyncio.run() is how you execute async code from a regular .py file
    asyncio.run(main())