import os 
from dotenv import load_dotenv
from openai import OpenAI




load_dotenv("../ .env.local")

client = OpenAI(base_url = "https://integrate.api.nvidia.com/v1" , api_key=os.environ[MINIMAX_API_KEY])