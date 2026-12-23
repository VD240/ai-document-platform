AI Document Platform

An AI-powered document platform built using Python, FastAPI and modern web technologies. It provides PDF question answering and ATS-based resume analysis in one application.

# AI Document Platform

## Screenshots

### Home Page
![Home Page](screenshots/home.png)

### PDF Assistant
![PDF Assistant](screenshots/ai-pdf.png)

### ATS Resume Analyzer
![ATS Resume Analyzer](screenshots/ats-resume.png)

Features

1. AI PDF Assistant

- Upload PDF documents.
- Extract text using PyMuPDF.
- Ask questions about uploaded documents.
- Generate answers using Llama 3.2 through Ollama.

2. ATS Resume Analyzer

- Upload your resume.
- Provide a job description.
- Analyze resume keywords.
- Calculate a matching score.
- Identify matched and missing keywords.
- Receive suggestions to improve your resume.

Technologies Used

Technology| Purpose
Python| Backend programming
FastAPI| Backend API framework
HTML| Web page structure
CSS| Styling and design
JavaScript| Frontend functionality
PyMuPDF| PDF text extraction
Ollama| Local AI model runtime
Llama 3.2| AI-powered PDF question answering

Project Structure

AI-Document-Platform/
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── screenshots/
│   ├── home.png
│   ├── pdf-assistant.png
│   └── ats-analyzer.png
│
└── static/
    ├── home.html
    ├── index.html
    ├── ats-analyzer/
    │   └── index.html
    └── images/

Installation and Setup

Prerequisites

- Python 3.10 or later
- Git
- Ollama (for PDF AI question answering)

Step 1: Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

cd AI-Document-Platform

Step 2: Create a virtual environment

python -m venv venv

Activate it on Windows:

venv\Scripts\activate

Step 3: Install dependencies

pip install -r requirements.txt

Step 4: Set up Ollama

Download Ollama from:

https://ollama.com/

Download the Llama 3.2 model:

ollama pull llama3.2

Make sure Ollama is running before using the PDF Assistant.

Step 5: Run the application

uvicorn main:app --reload

Open your browser:

http://127.0.0.1:8000/

How It Works

PDF Assistant workflow:

1. User uploads a PDF.
2. FastAPI receives the document.
3. PyMuPDF extracts its text.
4. The user asks a question.
5. Relevant document text is sent to Ollama.
6. Llama 3.2 generates an answer.

ATS Resume Analyzer workflow:

1. User uploads a resume.
2. User provides a job description.
3. Backend extracts resume text.
4. The analyzer compares relevant keywords.
5. The application displays a matching score and improvement suggestions.

Future Improvements

- Improved semantic job-description matching.
- More meaningful ATS scoring.
- Downloadable resume analysis reports.
- Support for multiple PDFs per user.
- Improved PDF question-answering speed.
- Better error handling and validation.

AI Model and Licensing

The PDF Assistant uses Ollama as its local model runtime and Meta Llama 3.2 for AI-powered question answering.

Users must install Ollama and download the model separately. Refer to the original model license for applicable terms.

- Ollama: https://github.com/ollama/ollama
- Llama: https://www.llama.com/

Author

Developed as a personal AI and full-stack development project.