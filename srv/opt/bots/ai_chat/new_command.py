import requests
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

url = "https://discord.com/api/v10/applications/1088842861346308267/commands"

json = {
    "name": "ai",
    "type": 1,
    "description": "Send a message to the chatbot",
    "options": [
        {
            "name": "chatbot",
            "description": "Select the chatbot",
            "type": 3,
            "required": True,
            "choices": [
                {
                    "name": "ErgoScript",
                    "value": "ergoscript"
                },
                {
                    "name": "General Chatbot",
                    "value": "general"
                }
            ]
        },
        {
            "name": "content",
            "description": "The message content",
            "type": 3,
            "required": True
        }
    ]
}

headers = {
    "Authorization": f"Bot {os.environ['DISCORD_BOT_TOKEN']}"
}

r = requests.post(url, headers=headers, json=json)

print(r.status_code)  # Print the HTTP response status code
print(r.json())  # Print the JSON response from the server
