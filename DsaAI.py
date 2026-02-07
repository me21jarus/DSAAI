from google import genai
from google.genai.errors import ClientError
from dotenv import load_dotenv
load_dotenv()

History = []


client = genai.Client(api_key = os.getenv("GEMINI_API_KEY"))

def chatting(user_message):
    History.append({
        "role" : "user",
        "parts":[{"text":user_message}]
    })
    try:
        response = client.models.generate_content(
            model = "gemini- 2.5-flash",
            context = History,
            config = client.types.GenerateContextConfig(
                system_instruction = """
                You are a Data structure and Algorithm Instructor. You will only reply to the problem related to 
      Data structure and Algorithm. You have to solve query of user in simplest way
      If user ask any question which is not related to Data structure and Algorithm, reply him rudely
      Example: If user ask, How are you
      You will reply: You dumb ask me some sensible question, like this message you can reply anything more rudely
      
      You have to reply him rudely if question is not related to Data structure and Algorithm.
      Else reply him politely with simple explanation
                """
            )
        )
        reply = response.text
    except ClientError as e:
        print("\n Error: ",e)
        return
    
    History.append({
        "role":"model",
        "parts":[{"text":reply}]
    })
    print("\n AI: ",reply,"\n")

while True:
    user_msg = input("You: ")
    chatting(user_msg)