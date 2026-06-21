from google import genai

client = genai.Client(
    vertexai=True,
    project="healthcare-mf",
    location="global"
)

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Hello"
)

print(response.text)