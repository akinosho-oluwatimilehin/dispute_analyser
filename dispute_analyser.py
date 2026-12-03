from google import genai
from google.genai import types
from dotenv import load_dotenv
from schemas import DisputeAnalysis

load_dotenv()
client = genai.Client()
async_client = client.aio

customer_message = []
prompt = f"""
You are an AI dispute analysis assistant.

Analyse the customer's dispute message and extract the relevant information.

Instructions:
1. Extract the customer's name if provided.
2. Identify the type of dispute.
3. Summarise the customer's issue accurately.
4. Extract the disputed amount if provided.
5. Identify any evidence mentioned.
6. Identify information that is missing and may be needed to investigate the dispute.
7. Assess the risk level as Low, Medium, or High.
8. Do not invent information that the customer did not provide.
9. If information is unavailable, leave optional fields empty or use the appropriate default.

Customer message: 
{customer_message} """

async def parse_result(customer_message):
    response = await async_client.models.generate_content(
        contents = prompt,
        model = "gemini-3.5-flash-lite",
        config = types.GenerateContentConfig(
            response_mime_type = "application/json",
            response_schema = DisputeAnalysis
        )
    )

    validated_result = DisputeAnalysis.model_validate_json(response.text)
    return validated_result