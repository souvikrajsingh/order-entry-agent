import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "openai/gpt-oss-120b";
client = Groq(
    api_key=os.getenv("GROQ_API_KEYS")
)

def chat (messages, tools=None):
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        tools=tools,
        tool_choice= "auto" if tools else "none",
    )
    return(response.choices[0].message)

if __name__ == "__main__":
    reply = chat([{"role": "user" , "content" : "Say hello in five words."}])
    print(reply.content)


