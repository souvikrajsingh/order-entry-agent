
import json
from decimal import Decimal
from .llm import chat
from .tools import (
    TOOLS,
    find_customer,
    match_product,
    check_stock,
    create_order,
)

TOOL_FUNCTIONS = {
    "find_customer": find_customer,
    "match_product": match_product,
    "check_stock": check_stock,
    "create_order": create_order,
}

SYSTEM_PROMPT = """
You are an order-entry assistant for a manufacturing company.

Read the customer's email and use the tools to:

1. Find the customer using their email address.
2. Match every product mentioned.If a product has zero or multiple matches, it is unclear.
3. Check stock for every matched product.
4. Create the order:
    - Use status 'draft_order' only if everything is clear and in stock.
    - Otherwise, use status 'flag_for_human'.

Never guess a product or quantity.
Finish with a short reply to the customer.
"""
def json_serializer(obj):
    if isinstance(obj, Decimal):
        return float(obj)

    raise TypeError(f"Type {type(obj).__name__} is not JSON serializable")

def run_agent(email_text, max_steps=10):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": email_text},
    ]

    for step in range(max_steps):
        reply = chat(messages, TOOLS)

        if not reply.tool_calls:
            return reply.content

        messages.append({
            "role": "assistant",
            "content": reply.content or "",
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments,
                    },
                }
                for call in reply.tool_calls
            ],
        })

        for call in reply.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments)

            if name not in TOOL_FUNCTIONS:
                raise ValueError(f"Unknown tool: {name}")

            result = TOOL_FUNCTIONS[name](**args)

            print(f" -> {name}({args}) = {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result, default=json_serializer),
            })

    return "Stopped: too many steps."


if __name__ == "__main__":
    email = """
From: ravi@saktifab.in

Hi, this is Ravi from Shakti Fab.
Please send 120 Steel L-Bracket 19mm and 50 Hinge 35mm
to our Pune plant.
"""

    print(run_agent(email))
