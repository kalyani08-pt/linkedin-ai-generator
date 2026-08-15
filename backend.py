import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found. Please check your .env file.")

# Configure the Gemini API
genai.configure(api_key=api_key)

def generate_linkedin_post(topic: str, tone: str, industry: str) -> str:
    """
    Generates a structured, professional LinkedIn post using Gemini.
    """
    # Using the active frontier flash model endpoint
    model = genai.GenerativeModel("gemini-3.7-flash")
    
    prompt = f"""
    You are an expert professional copywriter and social media manager. 
    Your task is to create a professional, engaging LinkedIn post.
    
    - Topic: {topic}
    - Tone: {tone}
    - Target Industry: {industry}
    
    The post must follow this structure:
    1. A strong, attention-grabbing hook.
    2. Clear, concise paragraphs explaining the core value or insight.
    3. 3-5 relevant hashtags at the end.
    
    Make it sound authentic and impactful.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating post: {e}"