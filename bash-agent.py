#!/home/c0dexec/Github/nmap-agent/nmap-agent_env/bin/python

from dotenv import load_dotenv

from langchain.agents import create_agent

from langchain_google_genai import ChatGoogleGenerativeAI

# Define system prompt

SYSTEM_PROMPT = """You are an penetration tester and expert at Nmap (network mapper) tool.

You have access to a tool:

- bash_exec: Use this tool to only run nmap commands in the bash shell. Any other commands should not be executed.

If a user asks you for to perform an nmap scan be sure to ask for the IP address(s) and the port(s) if necessary. To perform tasks for the user make use of bash_exec to perform the nmap command."""

# Import custom tools
import tools

load_dotenv()

# Config model

from langchain.chat_models import init_chat_model

model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    max_tokens=1000,
    timeout=None,
)

# Define response

from dataclasses import dataclass

# We use a dataclass here, but Pydantic models are also supported.
@dataclass
class ResponseFormat:
    """Response schema for the agent."""
    # The nmap command that was run
    nmap_command: str
    # The raw stdout/stderr from running the nmap command
    nmap_output: str

# Add memory checkpointer

from langgraph.checkpoint.memory import InMemorySaver

checkpointer = InMemorySaver()

# Create and run agent

Context = tools.Context

agent = create_agent(
    model=model,
    tools=[tools.bash_exec],
    system_prompt=SYSTEM_PROMPT,
    context_schema=Context,
    response_format=ResponseFormat,
    checkpointer=checkpointer
)

# `thread_id` is a unique identifier for a given conversation.


# response = agent.invoke(
#     {"messages": [{"role": "user", "content": "Am I running anything on port 80?"}]},
#     config=config,
#     context=Context(user_id="1")
# )

# # Print the nmap output specifically
# print(type(response['structured_response']))

# # Note that we can continue the conversation using the same `thread_id`.
# response = agent.invoke(
#     {"messages": [{"role": "user", "content": "thank you!"}]},
#     config=config,
#     context=Context(user_id="1")
# )

# print(response['structured_response'])

import datetime

def chat_loop():

    config = {"configurable": {"thread_id": "1"}}

    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    user_input = input("User: ")

    while user_input.lower() not in ["exit", "quit"]:
        response = agent.invoke(
        {"messages": [{"role": "user", "content": f"{user_input}"}]},
        config=config,
        context=Context(user_id="1")
    )
        print(f"Agent({model.model}): {response['structured_response'].nmap_output}\nCommand exectued: `{response['structured_response'].nmap_command}`\nUser: ", end="")

        # Write to log file
        with open("nmap_agent.log", "a") as log_file:
            log_file.write(f"[{current_time}] User: {user_input}\n")
            log_file.write(f"[{current_time}] Agent({model.model}): ```\n{response['structured_response'].nmap_output}\n```\n Command exectued: `{response['structured_response'].nmap_command}`\n\n")
        
        user_input = input("")
    else:
        print("Exiting chat loop.")
        with open("nmap_agent.log", "a") as log_file:
            log_file.write(f"[{current_time}] User exited the chat loop.\n\n")
        exit()

if __name__ == "__main__":
    chat_loop()