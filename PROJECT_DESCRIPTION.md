# OSS Finder

**AI-powered open source repository discovery tool that matches GitHub projects to your documentation.**

## What It Does

Upload a PDF of your project documentation, and OSS Finder uses AI to understand what you're trying to build—not just the technologies you mention. It then finds GitHub repositories that actually solve similar problems.

## Key Features

- 🤖 **AI-Powered Analysis**: Uses PydanticAI + Google Gemini to understand project intent
- 🔍 **Smart Matching**: Finds complete solutions (e.g., full chatbot frameworks instead of individual NLP tools)
- 📊 **Semantic Search**: RAG-powered search through your documentation using Weaviate
- 💬 **Interactive Chat**: Ask questions about your project and get AI-powered recommendations
- 🎯 **Description-Based Ranking**: Ranks repositories by relevance to your use case, not popularity
- ⚡ **Auto-Processing**: Upload → AI Analysis → Repository Recommendations in seconds

## How It Works

1. **Upload** your project documentation (PDF)
2. **AI analyzes** your project to understand goals and requirements
3. **Generates** descriptive search queries like "customer support chatbot with NLP"
4. **Searches** GitHub with semantic understanding
5. **Displays** relevant repositories ranked by actual usefulness

## Tech Stack

- **Frontend**: Next.js 15, React 19, CopilotKit, shadcn/ui
- **Backend**: FastAPI, PydanticAI, Google Gemini 2.5 Flash
- **Search**: GitHub REST API, Weaviate vector database
- **PDF Processing**: LandingAI ADE (Advanced Document Extraction)

## Why It's Different

Traditional search: `"python chatbot"` → TensorFlow, spaCy, NLTK  
**OSS Finder**: `"customer support chatbot application"` → Rasa, Botpress, actual chatbot solutions

Finds what you want to **build**, not just what you want to **use**.

---

*Built for developers who want to discover the right open source projects without wading through thousands of irrelevant results.*
