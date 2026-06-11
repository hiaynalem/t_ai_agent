import anthropic
from dotenv import load_dotenv
import os, json

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# response = client.messages.create(
#     model="claude-haiku-4-5-20251001",
#     max_tokens=1024,
#     messages=[
#         {"role": "user", "content": "Hello! What can you do?"}
#     ]
# )

# print(response.content[0].text)


#step 1:define message : list that keeps groing , 
#step 2: define tools : list of tools with name, description and input schema
#step 3: Orchestration : while looop: create a loop that takes user input and appends to messages
def check_work_order_status(order_id):
    database = {
        "WO-001": "In Progress",
        "WO-002": "Completed",
        "WO-003": "Pending Review"
    }
    result = database.get(order_id)
    
    if result is None:
        return "NOT_FOUND"
    return result

tools = [
    {
        "name": "check_work_order_status",
        "description": "Check the status of a work order",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The work order ID like WO-001"
                }
            },
            "required": ["order_id"]
        }
    }
]

messages = []

while True:
    user_input = input("You: ")
    if user_input == "quit":
        break

    messages.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system="""You are a water utility work order agent. 
        Help users check their work order status.
        If a work order comes back as NOT_FOUND, always tell the user:
        'We could not find that work order. Please call us at 1-800-WATER-01 
        or email support@waterutility.com and we will look into it for you.'""",
        tools=tools,
        messages=messages
    )

    if response.stop_reason == "tool_use":
        tool_block = next(b for b in response.content if b.type == "tool_use")
        order_id = tool_block.input["order_id"]
        result = check_work_order_status(order_id)

        messages.append({"role": "assistant", "content": response.content})
        messages.append({
            "role": "user",
            "content": [{
                "type": "tool_result",
                "tool_use_id": tool_block.id,
                "content": result
            }]
        })

        response2 = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            system="""You are a water utility work order agent.
            If a work order comes back as NOT_FOUND, always tell the user:
            'We could not find that work order. Please call us at 1-800-WATER-01 
            or email support@waterutility.com and we will look into it for you.'""",
            tools=tools,
            messages=messages
        )

        final = response2.content[0].text
        messages.append({"role": "assistant", "content": final})
        print(f"Agent: {final}")

    else:
        reply = response.content[0].text
        messages.append({"role": "assistant", "content": reply})
        print(f"Agent: {reply}")