from dotenv import load_dotenv
import anthropic

load_dotenv()  # must run before the client is created
client = anthropic.Anthropic()  # finds ANTHROPIC_API_KEY in the environment by itself

response = client.messages.create(
    model="claude-haiku-5-5",  # cheapest tier, fine for a test
    max_tokens=100,
    messages=[{"role": "user", "content": "Say hello in one short sentence."}],
)
print(response.content[0].text)