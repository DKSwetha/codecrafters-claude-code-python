import argparse
import os
import sys
import json

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    messages = [{"role": "user", "content": args.p}]
    while True:
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages=messages,
            max_tokens=100,
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": "Read",
                        "description": "Read and return the contents of a file",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "file_path": {
                                    "type": "string",
                                    "description": "The path to the file to read",
                                }
                            },
                            "required": ["file_path"],
                        },
                    },
                },
                {
                    "type": "function",
                    "function": {
                        "name": "Write",
                        "description": "Write content to a file",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "file_path": {
                                    "type": "string",
                                    "description": "The path to the file to write",
                                },
                                "content": {
                                    "type": "string",
                                    "description": "The content to write to the file",
                                },
                            },
                            "required": ["file_path", "content"],
                        },
                    },
                },
            ],
        )
        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")

        # You can use print statements as follows for debugging, they'll be visible when running tests.
        print("Logs from your program will appear here!", file=sys.stderr)
    

        messages.append(chat.choices[0].message)

        if not chat.choices[0].message.tool_calls:
            break

        for tool_call in chat.choices[0].message.tool_calls:
            tool_name = tool_call.function.name

            if tool_name == "Read":
                file_path = json.loads(tool_call.function.arguments)["file_path"]

                with open(file_path) as f:
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(f.read()),
                        }
                    )

            if tool_name == "Write":
                file_path = json.loads(tool_call.function.arguments)["file_path"]
                content = json.loads(tool_call.function.arguments)["content"]

                with open(file_path, "w") as f:
                    f.write(content)

                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(content),
                        }
                    )

    print(messages[-1].content)

        '''response = chat.choices[0].message
        response_message = chat.choices[0].message
        message_dict = {
            "role": response_message.role,
            "content": response_message.content,
        }
        if hasattr(response_message, "tool_calls") and response_message.tool_calls:
            message_dict["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in response_message.tool_calls
            ]
        messages.append(message_dict)
        if not message_dict.get("tool_calls"):
            print(response.content)
            break
        for tc in response.tool_calls:
            args_dict = json.loads(tc.function.arguments)
            if tc.function.name == "Read":
                with open(args_dict["file_path"], "r") as f:
                    result = f.read()
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": result,
                        }
                    )
                    



    # TODO: Uncomment the following line to pass the first stage
    # print(chat.choices[0].message.content)
     message = chat.choices[0].message
    if message.tool_calls:
        for tc in message.tool_calls:
            args = json.loads(tc.function.arguments)
            if tc.function.name == "Read":
                with open(args["file_path"]) as f:
                    print(f.read())
    else:
        print(message.content)'''



if __name__ == "__main__":
    main()
