import discord
import requests
import json
import os
import logging
from dotenv import load_dotenv

load_dotenv()  # load environment variables from .env file

intents = discord.Intents.default()
client = discord.Client(intents=intents)
logger = logging.getLogger(__name__)

def make_chatbase_request(content, chatbotId):
    print("Chatbot ID:", chatbotId)  # Print the Chatbot ID
    url = 'https://www.chatbase.co/api/v1/chat'
    headers = {
        'Authorization': 'Bearer ' + os.environ['CHATBASE_API_KEY'],
        'Content-Type': 'application/json'
    }
    data = {
        "messages": [
            {
                "role": "assistant",
                "content": content
            }
        ],
        "stream": False,
        "temperature": 0,
        "model": "gpt-3.5-turbo",
        "chatbotId": chatbotId
    }

    print("Chatbase API request:", data)  # Print the API request

    response = requests.post(url, headers=headers, json=data)
    json_data = response.json()

    print("Chatbase API response:", json_data)  # Print the API response

    if response.status_code == 200:
        return json_data['text']
    else:
        raise Exception('Error: ' + json_data['message'])

@client.event
async def on_ready():
    logger.info(f'We have logged in as {client.user}')

@client.event
async def on_interaction(interaction):
    print("Interaction received")  # Print interaction received
    if interaction.type == discord.InteractionType.application_command:
        print("Application command received")  # Print application command received
        if interaction.data['name'] == 'ai':
            print("Slash command 'ai' received")  # Print slash command received
            options = interaction.data['options']
            chatbot_option = next((opt for opt in options if opt['name'] == 'content'), None)
            if chatbot_option:
                print("Content option found")
                content = chatbot_option['value']
                chatbot_id = next((opt for opt in options if opt['name'] == 'chatbot'), None)
                if chatbot_id:
                    print("Chatbot option found")
                    chatbot_id = chatbot_id['value']
                    if chatbot_id == 'ergoscript':
                        await interaction.response.send_message(content='Thinking...\n\nPlease note, as a large language model I am prone to hallucinations. My answers should only be used as guidance.', ephemeral=True)
                        # Set chatbotId for ErgoScript
                        chatbotId = 'INAIfQ2ts4E6ykf4rseVu'
                    else:
                        await interaction.response.send_message(content='Thinking...\n\nPlease note, as a large language model I am prone to hallucinations. My answers should only be used as guidance.', ephemeral=True)
                        # Set chatbotId for General Chatbot
                        chatbotId = 'zxB2uzZfYoHIpA98eTzgM'

                    try:
                        response_text = make_chatbase_request(content, chatbotId)
                        print("Chatbase request successful")  # Print successful Chatbase request
                        await interaction.followup.send(content=response_text)
                        print("Response sent")  # Print response sent
                    except (requests.HTTPError, KeyError) as e:
                        logger.error(f"Error: {e}")
                        print("Error occurred:", e)
@client.event
async def on_reaction_add(reaction, user):
    if str(reaction.emoji) == '🧵' and user != client.user:
        channel = reaction.message.channel
        message = await channel.fetch_message(reaction.message.id)
        content = message.content
        print("Reaction Added Content:", content)  # Print content of the reacted message

        chatbotId = 'zxB2uzZfYoHIpA98eTzgM'  # Set chatbotId for General Chatbot

        try:
            response_text = make_chatbase_request(content, chatbotId)
            print("Chatbase request successful")  # Print successful Chatbase request

            thread = await message.create_thread(name="Thinking...")
            await thread.send(content=response_text)
            print("Response sent in a thread")  # Print response sent in a thread
        except (requests.HTTPError, KeyError) as e:
            logger.error(f"Error: {e}")
            print("Error occurred:", e)

    elif str(reaction.emoji) == '❓' and user != client.user:
        channel = reaction.message.channel
        message = await channel.fetch_message(reaction.message.id)
        content = message.content
        print("Reaction Added Content:", content)  # Print content of the reacted message

        chatbotId = 'zxB2uzZfYoHIpA98eTzgM'  # Set chatbotId for General Chatbot

        try:
            response_text = make_chatbase_request(content, chatbotId)
            print("Chatbase request successful")  # Print successful Chatbase request

            if len(response_text) > 2000:
                response_text = response_text[:1997] + "..."
                print("Truncated response text")  # Print truncated response text

            await message.reply(response_text, mention_author=False)
            print("Response sent as a reply")  # Print response sent as a reply
        except (requests.HTTPError, KeyError) as e:
            logger.error(f"Error: {e}")
            print("Error occurred:", e)



# Run the bot
import os
from dotenv import load_dotenv
load_dotenv()
bot_token = os.getenv('DISCORD_BOT_TOKEN')
if not bot_token:
    raise RuntimeError('DISCORD_BOT_TOKEN not set in environment or .env file')
client.run(bot_token)
