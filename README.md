# Resume AI Assistant

A free, open-source alternative to Rezi.ai that helps you optimize your resume with AI-powered suggestions and improvements.

## Features

- 📝 Resume parsing and analysis
- 🤖 AI-powered content suggestions
- 🎯 ATS optimization
- 💡 Real-time feedback
- 🔄 Alternative phrasing generation
- 🏢 Industry-specific recommendations
- 🌐 Modern, responsive web interface

## Tech Stack

- Frontend: Next.js 14 with TypeScript
- Backend: Python FastAPI
- AI: OpenAI API (optional)
- Styling: Tailwind CSS
- Database: SQLite (for user data)

## Getting Started

### Prerequisites

- Node.js 18+
- Python 3.9+
- OpenAI API key (optional)

### Installation

1. Clone the repository
2. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```
3. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key (optional)

### Running the Application

1. Start the backend:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. Start the frontend:
   ```bash
   cd frontend
   npm run dev
   ```

3. Open http://localhost:3000 in your browser

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details. 