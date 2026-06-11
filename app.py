from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv
import pandas as pd
import os

# ==========================
# LOAD ENVIRONMENT VARIABLES
# ==========================

load_dotenv()

# ==========================
# FLASK APP
# ==========================

app = Flask(__name__)

# ==========================
# GROQ CLIENT
# ==========================

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# ==========================
# SUBJECT NAMES
# ==========================

subject_names = {
    "daa": "Design & Analysis of Algorithms",
    "dbms": "Database Management Systems",
    "coa": "Computer Organization & Architecture",
    "ml": "Machine Learning",
    "fullstack": "Full Stack Development"
}

# ==========================
# ANALYSIS ENGINE
# ==========================

def analyze_subject(subject):

    filepath = os.path.join(
        "datasets",
        f"{subject.lower()}.csv"
    )

    if not os.path.exists(filepath):
        return [], []

    try:
        df = pd.read_csv(filepath)

    except Exception:
        return [], []

    if len(df) == 0:
        return [], []

    topic_frequency = (
        df["Topic"]
        .value_counts()
        .reset_index()
    )

    topic_frequency.columns = [
        "topic",
        "frequency"
    ]

    total_questions = len(df)

    results = []

    for _, row in topic_frequency.iterrows():

        confidence = round(
            (row["frequency"] / total_questions) * 100,
            2
        )

        results.append({
            "topic": row["topic"],
            "frequency": int(row["frequency"]),
            "confidence": confidence
        })

    predictions = []

    top_topics = results[:5]

    for item in top_topics:

        topic = item["topic"]

        topic_questions = df[
            df["Topic"] == topic
        ]["Question"].tolist()

        unique_questions = []

        for q in topic_questions:

            if q not in unique_questions:
                unique_questions.append(q)

        predictions.append({
            "topic": topic,
            "questions": unique_questions[:5]
        })

    return results, predictions


# ==========================
# CHATBOT
# ==========================

def ask_examsense(question):

    prompt = f"""
You are ExamSense AI.

You are an expert engineering tutor.

Rules:
- Answer in markdown.
- Use headings.
- Use bullet points.
- Give exam-oriented explanations.
- Keep answers clear and concise.

Question:
{question}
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


# ==========================
# ROUTES
# ==========================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


@app.route("/chat")
def chat():

    return render_template(
        "chat.html"
    )


@app.route("/ask", methods=["POST"])
def ask():

    question = request.form.get(
        "question",
        ""
    )

    if question.strip() == "":

        return jsonify({
            "answer":
            "Please enter a question."
        })

    try:

        answer = ask_examsense(
            question
        )

        return jsonify({
            "answer": answer
        })

    except Exception as e:

        return jsonify({
            "answer":
            f"Error: {str(e)}"
        })


@app.route("/analyze", methods=["POST"])
def analyze():

    subject = request.form.get(
        "subject",
        ""
    ).strip().lower()

    results, predictions = analyze_subject(
        subject
    )

    if not results:

        return render_template(
            "result.html",
            error=True,
            subject="Unknown Subject",
            results=[],
            predictions=[],
            labels=[],
            frequencies=[]
        )

    labels = [
        row["topic"]
        for row in results[:10]
    ]

    frequencies = [
        row["frequency"]
        for row in results[:10]
    ]

    full_subject_name = subject_names.get(
        subject,
        subject.upper()
    )

    return render_template(
        "result.html",
        error=False,
        subject=full_subject_name,
        results=results,
        predictions=predictions,
        labels=labels,
        frequencies=frequencies
    )


# ==========================
# RUN APP
# ==========================

if __name__ == "__main__":

    app.run(
        debug=True
    )