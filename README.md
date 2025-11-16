# AI-Powered Resume-Based Content Recommendation System

A full-stack web application that analyzes your resume and recommends personalized daily tech content (articles, videos, papers) using an intelligent multi-agent AI workflow powered by Google Gemini.

##  Features

- **Resume Analysis**: Upload your PDF resume and extract technical skills automatically
- **Multi-Agent AI Pipeline**: 
  - **Agent 1 (Skill Extractor)**: Analyzes resume and extracts 10-20 core technical skills
  - **Agent 2 (Content Finder)**: Searches Google and YouTube for relevant content
  - **Agent 3 (Evaluator)**: Scores content on relevance, depth, and recency
  - **Agent 4 (Curator)**: Selects top 5 diverse, high-quality recommendations
- **Self-Correction Loop**: Automatically improves results if initial scores are low
- **Personalized Preferences**: Add custom learning preferences for better recommendations
- **Interactive Feedback**: Like, dislike, or save recommendations to improve future results
- **Modern UI**: Beautiful glassmorphism design with smooth animations
- **Real-time Processing**: See AI agents working in real-time

##  Architecture

```
content-recommender/
├── backend/                  # FastAPI Python backend
│   ├── main.py              # Main API server with endpoints
│   ├── agents/              # Multi-agent pipeline
│   │   ├── skill_extractor.py    # Agent 1: Extract skills
│   │   ├── content_finder.py     # Agent 2: Find content
│   │   ├── evaluator.py          # Agent 3: Evaluate quality
│   │   └── curator.py            # Agent 4: Curate recommendations
│   ├── utils/               # Utility modules
│   │   ├── pdf_parser.py         # PDF text extraction
│   │   └── gemini_client.py      # Gemini API wrapper
│   ├── requirements.txt     # Python dependencies
│   └── env.example          # Environment variables template
│
├── frontend/                # React frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── Navigation.js
│   │   │   ├── ResumeUpload.js
│   │   │   ├── SkillsDashboard.js
│   │   │   └── Recommendations.js
│   │   ├── api/
│   │   │   └── client.js         # API client with Axios
│   │   ├── App.js           # Main app component
│   │   └── index.css        # Tailwind CSS styles
│   ├── package.json         # Node dependencies
│   ├── tailwind.config.js   # Tailwind configuration
│   └── postcss.config.js    # PostCSS configuration
│
└── README.md               # This file
```

##  Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.8+)
- **LLM**: Google Gemini API (gemini-1.5-flash)
- **Vector Store**: ChromaDB (local mode)
- **APIs**: 
  - Google Custom Search API
  - YouTube Data API v3
- **PDF Processing**: PyPDF2

### Frontend
- **Framework**: React 19
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Icons**: React Icons
- **Notifications**: React Toastify

##  Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- Google Gemini API key ([Get it here](https://makersuite.google.com/app/apikey))
- Google Custom Search API key and Search Engine ID ([Setup guide](https://developers.google.com/custom-search/v1/overview))

## Setup Instructions

### 1. Clone the Repository

```bash
cd content-recommender
```

### 2. Backend Setup

#### Install Python Dependencies

```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

#### Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
cp env.example .env
```

Edit `.env` and add your API keys:

```env
# Google Gemini API Key
API_KEY=your_gemini_api_key_here

# Google Custom Search API
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_CX_ID=your_custom_search_engine_id_here
```

#### Run the Backend Server

```bash
python main.py
# OR
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### 3. Frontend Setup

#### Install Node Dependencies

```bash
cd frontend
npm install
```

#### Configure API URL (Optional)

Create a `.env` file in the `frontend/` directory:

```env
REACT_APP_API_URL=http://localhost:8000
```

#### Run the Frontend

```bash
npm start
```

The app will open at `http://localhost:3000`

##  How to Use

### Step 1: Upload Resume
1. Click "Select PDF File" or drag & drop your resume PDF
2. Optionally add custom preferences (e.g., "Cloud Computing, DevOps")
3. Click "Upload & Analyze"

### Step 2: Review Skills
1. See extracted skills categorized by type (languages, frameworks, tools, cloud)
2. Select suggested preferences or add custom ones
3. Click "Get Recommendations"

### Step 3: Explore Recommendations
1. Browse 5 curated content recommendations (articles & videos)
2. See AI scores and reasoning for each recommendation
3. Like, dislike, or save items for future improvements
4. Click "Read More" to open content in a new tab

## Multi-Agent Pipeline

### Agent 1: Skill Extractor
- Analyzes resume text using Gemini AI
- Extracts 10-20 technical skills, tools, and frameworks
- Stores skills in ChromaDB for future reference
- Suggests content preferences based on skills

### Agent 2: Content Finder
- Generates 5-7 search queries from skills
- Searches Google Custom Search API (filtered to tech domains)
- Searches YouTube Data API for videos
- Returns 15-20 raw content items with metadata

### Agent 3: Evaluator
- Scores each item on:
  - Relevance to skills (0-10)
  - Technical depth (0-10)
  - Recency (0-10)
- Calculates overall score (average)
- Triggers retry if average score < 7.0

### Agent 4: Curator
- Selects final 5 recommendations
- Ensures diversity across topics
- Prioritizes high scores and reputable sources
- Adds summaries and reasoning

### Self-Correction Loop
- If initial results have low average score (< 7.0)
- Gemini generates alternative search queries
- Content Finder re-searches with new queries
- Evaluator re-scores improved results

##  API Endpoints

### `POST /api/upload-resume`
Upload PDF resume and extract skills

**Request**: Multipart form data
- `file`: PDF file
- `preferences`: Optional comma-separated preferences

**Response**:
```json
{
  "success": true,
  "skills": ["Python", "React", "Docker", ...],
  "suggested_preferences": ["Advanced Python", "Cloud Architecture", ...],
  "total_skills": 15
}
```

### `GET /api/recommendations`
Get curated content recommendations

**Response**:
```json
{
  "success": true,
  "recommendations": [
    {
      "title": "Advanced Python Techniques",
      "url": "https://...",
      "source": "article",
      "summary": "...",
      "why_recommended": "...",
      "score": 8.5
    },
    ...
  ],
  "processing_time": 12.34,
  "agent_logs": {...}
}
```

### `POST /api/feedback`
Submit feedback on recommendations

**Request**:
```json
{
  "recommendation_id": "rec_0",
  "action": "like"  // "like", "dislike", or "save"
}
```

### `POST /api/preferences`
Update user preferences

**Request**:
```json
{
  "preferences": ["Cloud Computing", "DevOps", ...]
}
```

##  UI/UX Features

- **Glassmorphism Design**: Modern frosted glass effect with backdrop blur
- **Gradient Accents**: Cyan to purple gradient throughout
- **Smooth Animations**: Fade-in, slide-up, and hover effects
- **Responsive Layout**: Mobile-first design that works on all devices
- **Loading States**: Skeleton loaders and spinners for better UX
- **Toast Notifications**: Real-time feedback for all actions
- **Progress Indicator**: Visual stepper showing current stage
- **Interactive Cards**: Hover effects and smooth transitions

## Testing Checklist

- [ ] Upload various PDF resumes
- [ ] Test with resumes containing 0, 5, 10, 20+ skills
- [ ] Verify skill extraction accuracy
- [ ] Check recommendation relevance
- [ ] Test feedback submission
- [ ] Verify mobile responsiveness
- [ ] Test error scenarios (invalid PDF, API failures)
- [ ] Check loading states
- [ ] Verify self-correction loop triggers

##  Troubleshooting

### Backend Issues

**"API_KEY not found"**
- Make sure `.env` file exists in `backend/` directory
- Verify API keys are correct and not expired

**"ChromaDB initialization failed"**
- ChromaDB will run in local mode (this is expected)
- Check if port 8001 is available if using HTTP mode

**"No content found"**
- Verify Google API keys are valid
- Check if Custom Search Engine is configured correctly
- Ensure you haven't exceeded API quotas

### Frontend Issues

**"Network Error"**
- Ensure backend is running on port 8000
- Check CORS settings in backend
- Verify `REACT_APP_API_URL` in frontend `.env`

**Tailwind styles not working**
- Run `npm install` to ensure all dependencies are installed
- Check `tailwind.config.js` and `postcss.config.js` exist

##  Performance Metrics

- **Average Processing Time**: 10-20 seconds for full pipeline
- **Skills Extraction**: ~2-3 seconds
- **Content Search**: ~5-8 seconds
- **Evaluation & Curation**: ~5-7 seconds

##  Future Enhancements

- [ ] User authentication and persistent storage
- [ ] Daily email digest of recommendations
- [ ] More content sources (Medium, Dev.to, arXiv)
- [ ] Advanced filtering and sorting
- [ ] Recommendation history and analytics
- [ ] Social sharing features
- [ ] Multi-language support
- [ ] Export recommendations to PDF

## License

This project is open source and available under the MIT License.

##  Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

##  Contact

For questions or feedback, please open an issue on GitHub.

---