# AI Diary Friend 🌟

This project is a web-based journaling application that acts as your personal emotional companion. It provides a safe and supportive space to share your thoughts and feelings, offering empathetic responses and generating insights into your emotional patterns over time.

## ✨ Features

- **📝 Conversational Journaling**: A chat-based interface for writing diary entries.
- **💕 Empathetic AI Companion**: Get supportive and understanding responses from your AI friend.
- **🧠 Emotional Analysis**: Real-time analysis of your emotions, intensity, and mood.
- **📈 Insight Generation**: Generate weekly, monthly, and all-time insights into your emotional trends.
- **🔍 Memory Retrieval**: The AI can recall relevant past entries to provide context-aware responses.
- **🎨 Modern UI**: A clean and modern user interface built with React.
- **🔒 Secure & Private**: Your data is stored securely, and the application is designed with privacy in mind.

## 📜 Project Overview

The goal of this project is to create a journaling experience that feels like talking to a close friend. By leveraging the power of large language models (LLMs), the application can understand the user's emotional state and provide responses that are not only relevant but also empathetic and supportive.

###  flowchart

Here is a high-level overview of the application's architecture:

```mermaid
graph TD
    A[User] -->|Interacts with| B(React Frontend);
    B -->|API Requests| C{FastAPI Backend};
    C -->|Chat & Diary| D[Conversation & Diary Agents];
    D -->|Analyzes Emotions| E[Emotion Analyzer];
    D -->|Generates Responses| F[Conversation Agent];
    D -->|Stores & Retrieves Memories| G[Memory Manager];
    C -->|Insights| H[Insight Generator];
    E -->|Uses| I(Gemini API);
    F -->|Uses| I;
    H -->|Uses| I;
    G -->|Stores & Retrieves| J(ChromaDB);
    C -->|Stores & Retrieves Data| K(PostgreSQL Database);
    C -->|Caches Data| L(Redis);
```

## 🚀 Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

- [Node.js](https://nodejs.org/) (v14 or later)
- [Python](https://www.python.org/) (v3.10 or later)
- [Docker](https://www.docker.com/) (for running PostgreSQL and Redis)

### 🛠️ Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/ai-diary-friend.git
    cd ai-diary-friend
    ```

2.  **Set up the backend:**

    - Navigate to the `backend` directory:
      ```bash
      cd backend
      ```
    - Create a virtual environment:
      ```bash
      python -m venv venv
      ```
    - Activate the virtual environment:
      - On Windows:
        ```bash
        venv\Scripts\activate
        ```
      - On macOS/Linux:
        ```bash
        source venv/bin/activate
        ```
    - Install the required Python packages:
      ```bash
      pip install -r requirements.txt
      ```

3.  **Set up the frontend:**

    - Navigate to the `frontend` directory:
      ```bash
      cd ../frontend
      ```
    - Install the required Node.js packages:
      ```bash
      npm install
      ```

4.  **Set up environment variables:**

    - In the root directory of the project, you will find a file named `.env.example`. Create a copy of this file and name it `.env`.
    - Open the `.env` file and add your Gemini API key:
      ```
      GEMINI_API_KEY=your-gemini-api-key
      ```

5.  **Start the database and Redis:**

    - Make sure Docker is running on your machine.
    - In the root directory, run the following command to start the PostgreSQL and Redis containers:
      ```bash
      docker-compose up -d
      ```

### ▶️ Running the Application

1.  **Start the backend server:**

    - Navigate to the `backend/app` directory:
      ```bash
      cd ../backend/app
      ```
    - Start the FastAPI server:
      ```bash
      uvicorn main:app --reload
      ```
    - The backend server will be running at `http://localhost:8000`.

2.  **Start the frontend development server:**

    - Navigate to the `frontend` directory:
      ```bash
      cd ../../frontend
      ```
    - Start the React development server:
      ```bash
      npm start
      ```
    - The frontend application will be running at `http://localhost:3000`.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
