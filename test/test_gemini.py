# To run this code you need to install the following dependencies:
# pip install google-genai

import base64
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
load_dotenv()

def generate():
    client = genai.Client(
        api_key=os.environ.get("GEMINI_API_KEY"),
    )

    model = "gemini-2.5-pro"
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text="""你好
"""),
            ],
        ),
        types.Content(
            role="model",
            parts=[
                types.Part.from_text(text="""**Composing a Mandarin Greeting**

I've determined the user is speaking Mandarin. Now, I'm forming a suitable greeting. Considering the simplicity and commonality of \"你好！\" (Nǐ hǎo!), it seems appropriate.


**Drafting the Response**

I've crafted a full response, integrating the Mandarin greeting \"你好！\" and a polite offer of assistance: \"有什么可以帮助您的吗？\" This blends a friendly welcome with a direct query about the user's needs. I'm now ready to send this comprehensive response.


"""),
                types.Part.from_text(text="""你好！有什么可以帮到你的吗？"""),
            ],
        ),
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text="""INSERT_INPUT_HERE"""),
            ],
        ),
    ]
    tools = [
        types.Tool(googleSearch=types.GoogleSearch(
        )),
    ]
    generate_content_config = types.GenerateContentConfig(
        thinking_config = types.ThinkingConfig(
            thinking_budget=-1,
        ),
        tools=tools,
        system_instruction=[
            types.Part.from_text(text="""你是一个助手"""),
        ],
    )

    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=generate_content_config,
    ):
        print(chunk.text, end="")

if __name__ == "__main__":
    generate()
