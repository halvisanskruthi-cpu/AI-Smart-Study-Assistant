# 🎓 AI Study Assistant

> An intelligent, full-stack educational study assistant powered by **Flask** and **Google Gemini AI**. Transform your PDF textbooks and study materials into summaries, interactive quizzes, flashcards, and interactive AI tutoring sessions in seconds.

---

## 🌟 Features

### 📄 Intelligent Document Processing
- **PDF Upload & Text Extraction**: Upload PDF lecture notes, textbooks, or research papers with automatic text extraction using `PyMuPDF`.
- **Note Management**: Organize, view, search, and manage your study documents in a clean personal library.

### 🧠 Gemini AI-Powered Study Generation
- **Automated Summaries**: Generates comprehensive summaries with key takeaways, topic breakdowns, and core concepts.
- **Interactive Multiple-Choice Quizzes**: Auto-generates 15-question interactive quizzes with immediate feedback and detailed explanations.
- **Active Recall Flashcards**: Interactive flip flashcards for key terms, mechanisms, and definitions.
- **Interactive AI Tutor Chat**: Ask follow-up questions and study interactively with an AI model contextually aware of your uploaded notes.

### 📅 Study Planner & Analytics
- **Study Timeline**: Schedule study sessions, track upcoming tasks, and manage study goals.
- **Performance Analytics**: Track quiz attempts, scores, and learning progress over time.
- **Dashboard Overview**: Quick access to recent notes, daily timeline, and study statistics.

### 🔐 User Management & Security
- **Authentication**: Secure registration, login, and profile management with `Flask-Login` and password hashing.
- **Password Reset**: OTP-based email/security password reset flow.
- **Role-Based Controls**: Admin and student roles.

---

## 🛠️ Tech Stack

- **Backend Framework**: Python 3.10+, Flask
- **Database & ORM**: SQLite, Flask-SQLAlchemy
- **Authentication & Forms**: Flask-Login, Flask-WTF, email-validator
- **AI & Machine Learning**: Google Generative AI SDK (`google-generativeai`) — Gemini 3.6 Flash / Gemini Flash
- **PDF Parsing**: PyMuPDF (`fitz`)
- **Frontend**: HTML5, Jinja2 Templates, Vanilla CSS, Modern JavaScript
- **Environment Management**: `python-dotenv`

---

## 📁 Project Structure

```text
edu/
├── app/
│   ├── models/          # SQLAlchemy database models (User, Note, Quiz, Flashcard, Planner, etc.)
│   ├── routes/          # Flask blueprints (Auth, Main Dashboard, AI Services)
│   ├── services/        # External integrations (Gemini AI service, PDF parser)
│   ├── static/          # Static assets (CSS styles, JS scripts, images)
│   ├── templates/       # Jinja2 HTML templates (Dashboard, Quiz, Summary, Flashcards, etc.)
│   ├── utils/           # Helper forms and validators
│   └── uploads/         # Stored user-uploaded PDF files
├── config.py            # Application configuration settings
├── app.py               # Main Flask application entry point
├── requirements.txt     # Python project dependencies
├── .env                 # Environment variables configuration
└── README.md            # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites

- **Python**: Version 3.10 or higher installed.
- **Gemini API Key**: (Optional but recommended) Obtain a free key from [Google AI Studio](https://aistudio.google.com/).

---

### Installation Setup

1. **Navigate to the Project Directory**:
   ```bash
   cd d:/edu/edu
   ```

2. **Create & Activate Virtual Environment**:
   - **Windows (PowerShell / CMD)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **Linux / macOS**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install Required Packages**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   Create or edit `.env` file in the `edu/` directory:
   ```ini
   FLASK_ENV=development
   SECRET_KEY=your_super_secret_key_here
   DATABASE_URL=sqlite:///db.sqlite3
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   *Note: If `GEMINI_API_KEY` is omitted, the application will automatically fall back to built-in mock study asset generation for offline testing.*

---

## 🏃 Running the Application

1. **Start the Flask Development Server**:
   ```bash
   python app.py
   ```

2. **Access the Application**:
   Open your browser and navigate to:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

3. **Default Seed Account**:
   On first run, the database is automatically initialized and seeded with a default user:
   - **Email**: `alex@university.edu`
   - **Password**: `password`

---

## 💡 How to Use

1. **Log In** with your account or register a new user profile.
2. **Upload a PDF**: Go to the **Upload** tab and select a PDF file (up to 25MB).
3. **View AI Study Assets**:
   - **Summary**: Read auto-generated topic breakdowns and key takeaways.
   - **Quiz**: Test your knowledge with interactive 15-question MCQs.
   - **Flashcards**: Flip cards to review core definitions and concepts.
   - **AI Tutor**: Chat with AI to clarify confusing topics from your uploaded document.
4. **Plan Your Study**: Use the **Study Planner** to organize upcoming study sessions and track your completion stats.

---

## 📝 License

This project is open-source and intended for educational purposes.
