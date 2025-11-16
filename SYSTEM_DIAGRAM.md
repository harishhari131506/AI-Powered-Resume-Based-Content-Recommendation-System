# Visual System Diagram

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                    AI-POWERED CONTENT RECOMMENDER SYSTEM                      ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE (React)                          │
│                                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                 │
│  │   Upload     │───▶│    Skills    │───▶│Recommendations│                 │
│  │   Resume     │    │  Dashboard   │    │    Display    │                 │
│  └──────────────┘    └──────────────┘    └──────────────┘                 │
│                                                                              │
│  Features:                                                                   │
│  • Drag & Drop Upload       • Skill Categorization    • Interactive Cards   │
│  • PDF Validation           • Preference Selection    • Feedback Buttons    │
│  • Progress Indicator       • Custom Preferences      • External Links      │
│                                                                              │
└────────────────────────────────┬─────────────────────────────────────────────┘
                                 │ HTTP REST API
                                 │ (Axios Client)
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          BACKEND API (FastAPI)                               │
│                                                                              │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐               │
│  │ POST /upload   │  │ GET /recommend │  │ POST /feedback │               │
│  │    -resume     │  │    -ations     │  │                │               │
│  └────────────────┘  └────────────────┘  └────────────────┘               │
│                                                                              │
│  Features:                                                                   │
│  • CORS Enabled             • Session Management      • Error Handling      │
│  • Pydantic Validation      • Request Logging         • Auto Docs (/docs)  │
│                                                                              │
└────────────────────────────────┬─────────────────────────────────────────────┘
                                 │
                                 │ Orchestrates Multi-Agent Pipeline
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          MULTI-AGENT AI PIPELINE                             │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  AGENT 1: SKILL EXTRACTOR                                             │  │
│  │  ────────────────────────────────────────────────────────────────     │  │
│  │  Input: Resume Text                                                   │  │
│  │  Process: Gemini AI analyzes and extracts skills                      │  │
│  │  Output: 10-20 technical skills + suggested preferences               │  │
│  │  Storage: Skills stored in ChromaDB                                   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                    │                                         │
│                                    ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  AGENT 2: CONTENT FINDER                                              │  │
│  │  ────────────────────────────────────────────────────────────────     │  │
│  │  Input: Extracted skills                                              │  │
│  │  Process:                                                             │  │
│  │    1. Generate 5-7 search queries                                     │  │
│  │    2. Query Google Custom Search (articles)                           │  │
│  │    3. Query YouTube Data API (videos)                                 │  │
│  │  Output: 15-20 raw content items with metadata                        │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                    │                                         │
│                                    ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  AGENT 3: EVALUATOR                                                   │  │
│  │  ────────────────────────────────────────────────────────────────     │  │
│  │  Input: Content items + user skills                                   │  │
│  │  Process: Gemini AI scores each item on:                              │  │
│  │    • Relevance to skills (0-10)                                       │  │
│  │    • Technical depth (0-10)                                           │  │
│  │    • Recency (0-10)                                                   │  │
│  │  Output: Scored items with reasoning                                  │  │
│  │  Self-Check: If avg score < 7.0 → trigger retry                       │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                    │                                         │
│              ┌─────────────────────┴─────────────────────┐                  │
│              │ Average Score < 7.0?                      │                  │
│              └─────────┬──────────────────┬──────────────┘                  │
│                     YES│                  │NO                               │
│                        ▼                  │                                 │
│         ┌──────────────────────┐         │                                 │
│         │ SELF-CORRECTION LOOP │         │                                 │
│         │ ──────────────────── │         │                                 │
│         │ • Gemini generates   │         │                                 │
│         │   alternative queries│         │                                 │
│         │ • Return to Agent 2  │         │                                 │
│         │ • Re-search content  │         │                                 │
│         │ • Re-evaluate        │         │                                 │
│         └──────────┬───────────┘         │                                 │
│                    └──────────────────────┘                                 │
│                                    │                                         │
│                                    ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  AGENT 4: CURATOR                                                     │  │
│  │  ────────────────────────────────────────────────────────────────     │  │
│  │  Input: Evaluated & scored content items                              │  │
│  │  Process: Gemini AI intelligently selects:                            │  │
│  │    • Top 5 highest scoring items                                      │  │
│  │    • Ensures topic diversity                                          │  │
│  │    • Prioritizes reputable sources                                    │  │
│  │    • Avoids repetition                                                │  │
│  │  Output: Final 5 recommendations with summaries & reasoning           │  │
│  │  Storage: Stored in ChromaDB                                          │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
└────────────────────────────────┬─────────────────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
                    ▼            ▼            ▼
         ┌────────────────┐ ┌─────────┐ ┌──────────────┐
         │  Google Gemini │ │ Google  │ │   YouTube    │
         │   API (LLM)    │ │ Custom  │ │  Data API    │
         │                │ │ Search  │ │              │
         │ • Skill Extract│ │  API    │ │ • Video      │
         │ • Evaluation   │ │         │ │   Search     │
         │ • Curation     │ │ • Article│ │ • Metadata   │
         │ • Suggestions  │ │   Search │ │              │
         └────────────────┘ └─────────┘ └──────────────┘
                    │
                    ▼
         ┌────────────────┐
         │   ChromaDB     │
         │ (Vector Store) │
         │                │
         │ • User Skills  │
         │ • Content Items│
         │ • Feedback     │
         └────────────────┘

═══════════════════════════════════════════════════════════════════════════════

                          DATA FLOW SEQUENCE

1. USER UPLOADS RESUME (PDF)
   └─▶ Frontend validates file type & size
       └─▶ POST /api/upload-resume

2. BACKEND RECEIVES REQUEST
   └─▶ pdf_parser extracts text from PDF
       └─▶ Returns resume text

3. AGENT 1: SKILL EXTRACTION
   └─▶ Gemini API analyzes resume
       └─▶ Returns 10-20 skills
           └─▶ Stored in ChromaDB
               └─▶ Gemini suggests preferences

4. USER REVIEWS & CONFIRMS
   └─▶ Frontend displays categorized skills
       └─▶ User selects/adds preferences
           └─▶ GET /api/recommendations

5. AGENT 2: CONTENT SEARCH
   └─▶ Generate search queries
       └─▶ Google Custom Search (articles)
           └─▶ YouTube API (videos)
               └─▶ Returns 15-20 items

6. AGENT 3: EVALUATION
   └─▶ Gemini scores each item (relevance, depth, recency)
       └─▶ Calculate average score
           └─▶ If < 7.0: Self-correction loop
               └─▶ Generate new queries → Back to Agent 2

7. AGENT 4: CURATION
   └─▶ Gemini selects top 5 diverse items
       └─▶ Adds summaries & reasoning
           └─▶ Returns final recommendations
               └─▶ Stored in ChromaDB

8. USER INTERACTS
   └─▶ Views recommendations
       └─▶ Likes/dislikes/saves
           └─▶ POST /api/feedback
               └─▶ Feedback stored in ChromaDB

═══════════════════════════════════════════════════════════════════════════════

                      TECHNOLOGY STACK SUMMARY

Frontend (UI Layer)
├── React 19 (Component Framework)
├── Tailwind CSS (Styling)
├── Axios (HTTP Client)
├── React Icons (Icon Library)
└── React Toastify (Notifications)

Backend (API Layer)
├── FastAPI (Web Framework)
├── Uvicorn (ASGI Server)
├── Pydantic (Data Validation)
└── Python 3.8+ (Runtime)

AI/ML Layer
├── Google Gemini API (LLM - gemini-1.5-flash)
├── ChromaDB (Vector Database)
└── Custom Multi-Agent Pipeline

External APIs
├── Google Custom Search API (Content Discovery)
└── YouTube Data API v3 (Video Discovery)

Utilities
├── PyPDF2 (PDF Processing)
├── python-dotenv (Environment Management)
└── Requests (HTTP Library)

═══════════════════════════════════════════════════════════════════════════════
```

## Key Architectural Decisions

### Why Multi-Agent?
- **Separation of Concerns**: Each agent has one clear responsibility
- **Modularity**: Easy to test, debug, and improve individual agents
- **Scalability**: Can parallelize agents in future
- **Maintainability**: Changes to one agent don't affect others

### Why Gemini?
- **Structured Output**: Good at returning JSON
- **Fast**: Low latency compared to alternatives
- **Cost-effective**: Generous free tier
- **Versatile**: Handles multiple tasks (extraction, evaluation, curation)

### Why ChromaDB?
- **Vector Storage**: Semantic similarity search
- **Lightweight**: Easy to set up and run locally
- **Python Native**: Integrates seamlessly with FastAPI
- **Future-ready**: Can scale to cloud deployment

### Why React + Tailwind?
- **Modern Stack**: Industry standard
- **Fast Development**: Component reusability + utility classes
- **Beautiful UI**: Easy to create glassmorphism design
- **Great DX**: Hot reload, component devtools

═══════════════════════════════════════════════════════════════════════════════

