
from flask import Flask, render_template, request
from pypdf import PdfReader
import re
import io

app = Flask(__name__)

document_text = ""


def analyze_text(text):

    # Remove email addresses and phone numbers
    clean_text = re.sub(r'\S+@\S+', '', text)
    clean_text = re.sub(r'\b\d{10}\b', '', clean_text)

    # Extract words
    words = re.findall(r'\b[a-zA-Z+#]{2,}\b', clean_text.lower())

    # Split text into sentences
    sentences = re.split(r'(?<=[.!?])\s+', clean_text)

    # Remove short and irrelevant sentences
    important_sentences = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.split()) >= 6
    ]

    # Generate summary
    summary = " ".join(important_sentences[:3])

    # Common words to ignore
    stop_words = {
        "this", "that", "with", "from", "have",
        "were", "their", "there", "which", "about",
        "will", "would", "could", "should",
        "and", "the", "for", "are", "you",
        "bhargavi", "gmail", "career", "objective",
        "computer", "science", "engineering",
        "student", "aspiring", "phone", "email",
        "resume", "education", "skills", "basic",
        "beginner", "level", "expected", "graduation"
    }

    # Technical keywords
    technical_words = {
        "python", "java", "sql", "automation",
        "pandas", "excel", "programming",
        "database", "analysis", "data",
        "software", "object", "oriented",
        "csv", "problem", "solving"
    }

    keywords = []

    for word in words:
        if (
            word in technical_words
            and word not in keywords
            and word not in stop_words
        ):
            keywords.append(word)

    return summary, keywords[:10]


def answer_question(text, question):

    question_words = set(
        re.findall(r'\b[a-zA-Z]{3,}\b', question.lower())
    )

    sentences = re.split(r'(?<=[.!?])\s+', text)

    scored_sentences = []

    for sentence in sentences:

        sentence_words = set(
            re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())
        )

        score = len(question_words.intersection(sentence_words))

        if score > 0:
            scored_sentences.append((score, sentence.strip()))

    scored_sentences.sort(reverse=True)

    if not scored_sentences:
        return "Sorry, I could not find an answer in the uploaded document."

    return " ".join(
        sentence for score, sentence in scored_sentences[:3]
    )


@app.route("/", methods=["GET", "POST"])
def home():

    global document_text

    summary = ""
    keywords = []
    error = ""
    pdf_name = ""
    total_pages = 0
    answer = ""

    if request.method == "POST":

        text = request.form.get("research_text", "").strip()
        question = request.form.get("question", "").strip()

        pdf_file = request.files.get("research_pdf")

        if pdf_file and pdf_file.filename:

            try:
                pdf_name = pdf_file.filename

                reader = PdfReader(io.BytesIO(pdf_file.read()))

                total_pages = len(reader.pages)

                text = "\n".join(
                    page.extract_text() or ""
                    for page in reader.pages
                ).strip()

                if not text:
                    error = "No readable text found in this PDF."

            except Exception:
                error = "Unable to read this PDF."

        if text and not error:

            document_text = text

            summary, keywords = analyze_text(text)

        if question and not error:

            if document_text:
                answer = answer_question(document_text, question)

            else:
                error = "Please upload a PDF or enter text first."

        if not text and not question and not error:
            error = "Please enter text or upload a PDF."

    return render_template(
        "index.html",
        summary=summary,
        keywords=keywords,
        error=error,
        pdf_name=pdf_name,
        total_pages=total_pages,
        answer=answer
    )


if __name__ == "__main__":
    print("Starting AI Research Assistant...")
    app.run(debug=True)
