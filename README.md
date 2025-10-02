# OSS Finder - Research Paper to Open Source Repository Discovery

OSS Finder is an AI-powered tool that helps researchers discover relevant open source repositories based on their research papers. Upload a PDF of your research paper and get personalized recommendations for relevant open source projects.

## Features

### 🔍 **Smart Repository Discovery**
- Upload research papers in PDF format
- AI-powered analysis to find relevant repositories
- Relevance scoring based on research content
- Support for multiple programming languages and domains

### 💬 **AI Research Assistant**
- Interactive chat sidebar powered by CopilotKit
- Ask questions about discovered repositories
- Get comparisons between different projects
- Receive personalized recommendations
- Understand how repositories relate to your research

### 📊 **Comprehensive Repository Information**
- Repository statistics (stars, forks, watchers)
- Programming language and technology stack
- Project topics and tags
- License information
- Last update timestamps
- Owner and contributor information

### 🎨 **Modern UI/UX**
- Built with Next.js 15 and React 19
- shadcn/ui components for consistent design
- Responsive design for desktop and mobile
- Drag-and-drop PDF upload
- Real-time chat interface

## Tech Stack

### Frontend
- **Next.js 15** - React framework with App Router
- **React 19** - Latest React with concurrent features
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first CSS framework
- **shadcn/ui** - Beautiful UI component library
- **CopilotKit** - AI assistant integration
- **Lucide React** - Beautiful icons
- **React Dropzone** - File upload functionality

### Backend
- **PydanticAI** - AI agent framework
- **FastAPI** - Modern Python web framework
- **Google Gemini** - AI model integration
- **AG-UI** - Agent UI integration
- **CORS** - Cross-origin resource sharing

## Getting Started

### Prerequisites
- Node.js 18+ and npm
- Python 3.8+
- Google API key for Gemini model

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install Python dependencies:
   ```bash
   pip install pydantic-ai google-generativeai fastapi uvicorn python-dotenv
   ```

3. Create a `.env` file with your Google API key:
   ```
   GOOGLE_API_KEY=your_google_api_key_here
   ```

4. Start the backend server:
   ```bash
   python agent.py
   ```

The backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

The frontend will run on `http://localhost:3000` (or 3001 if 3000 is in use)

## Usage

### 1. Upload Research Paper
- Visit the application in your browser
- Drag and drop a PDF research paper or click to select
- Wait for the file to be processed

### 2. Explore Repositories
- Browse the discovered repositories sorted by relevance
- View repository statistics, descriptions, and topics
- Click on repository cards to visit GitHub pages
- Use filters to narrow down results by language or popularity

### 3. Chat with AI Assistant
- Use the chat sidebar to ask questions about repositories
- Get explanations of how repositories relate to your research
- Request comparisons between different projects
- Ask for personalized recommendations based on your goals

### 4. CopilotKit Integration
- Click the CopilotKit sidebar for advanced AI interactions
- Use structured commands like:
  - "Search for machine learning repositories"
  - "Compare TensorFlow and PyTorch"
  - "Get details about scikit-learn"
  - "Recommend repositories for my research goal"

## CopilotKit Actions

The AI assistant supports several structured actions:

- **searchRepositories**: Filter repositories by query, language, or stars
- **getRepositoryDetails**: Get comprehensive information about a specific repository
- **compareRepositories**: Side-by-side comparison of multiple repositories
- **getRecommendations**: Personalized suggestions based on research goals

## Project Structure

```
ossfinder/
├── backend/
│   ├── agent.py              # PydanticAI agent with FastAPI
│   ├── main.py              # Alternative entry point
│   └── .env                 # Environment variables
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx         # Main application page
│   │   ├── layout.tsx       # Root layout
│   │   ├── globals.css      # Global styles
│   │   └── api/
│   │       └── copilotkit/
│   │           └── route.ts # CopilotKit API endpoint
│   │
│   ├── components/
│   │   ├── ui/              # shadcn/ui components
│   │   ├── pdf-uploader.tsx # PDF upload component
│   │   ├── chat-sidebar.tsx # Chat interface
│   │   ├── repository-grid.tsx # Repository display
│   │   └── copilot-integration.tsx # CopilotKit actions
│   │
│   ├── lib/
│   │   ├── utils.ts         # Utility functions
│   │   └── copilot-config.ts # CopilotKit configuration
│   │
│   └── package.json         # Frontend dependencies
│
└── README.md               # This file
```

## Development

### Adding New Repository Data Sources
To integrate additional data sources for repository discovery:

1. Extend the repository interface in `components/repository-grid.tsx`
2. Add new API endpoints in the backend
3. Update the CopilotKit actions in `components/copilot-integration.tsx`

### Customizing AI Behavior
Modify the system prompts and actions in:
- `lib/copilot-config.ts` - Basic configuration
- `components/copilot-integration.tsx` - Advanced actions and context

### Styling and Themes
- Global styles: `app/globals.css`
- Component styles: Individual component files
- Theme variables: CSS custom properties in globals.css

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For questions, issues, or feature requests, please:
1. Check the existing issues on GitHub
2. Create a new issue with detailed information
3. Join our community discussions

---

Built with ❤️ using CopilotKit, Next.js, and PydanticAI