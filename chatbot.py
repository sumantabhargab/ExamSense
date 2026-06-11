from groq import Groq
from flask import Flask, render_template, request, jsonify

from dotenv import load_dotenv
import pandas as pd
import os


client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)



def ask_examsense(user_question):

    prompt = f"""
    You are ExamSense AI.

    You help engineering students prepare for exams.

    Answer clearly and concisely.

    Question:
    {user_question}
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content