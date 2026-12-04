# Daily Trends Digest Agent

An AI-powered daily technology news digest agent built in Python for the **Nexlevr Beginner Internship – Quest 2**.

The agent collects real-time technology news from 6 reputable RSS feeds, removes duplicate stories, ranks and selects the top 5 most recent and relevant articles, and uses **Google Gemini (`gemini-3.5-flash-lite`)** via the official `google-genai` SDK to generate:
1. A clean **5-bullet daily technology news digest** with beginner-friendly explanations and verified original source URLs.
2. **3 creative social media post ideas** tailored for a technology brand.

---

## About Nexlevr Beginner Quest 2

This project was developed as part of **Nexlevr Beginner Quest 2**, demonstrating practical Python automation, RSS data aggregation, deduplication, secure environment configuration, structured LLM output with Pydantic, and resilient error handling on Windows.

---

## Features

- **Multi-Feed RSS Collection**: Fetches news from 6 technology RSS feeds (TechCrunch, Ars Technica, The Verge, Wired, MIT Technology Review, and Hacker News).
- **Resilient Per-Feed Timeout Handling**: Each feed uses a 10-second HTTP timeout (`requests`) so one slow or unreachable feed logs a warning and never stops the rest of the pipeline.
- **Smart Deduplication**: Removes duplicate articles using normalized URLs (stripping tracking query parameters such as `utm_*`, `fbclid`, `gclid`) and normalized titles.
- **Recency & Relevance Ranking**: Scores articles by publication recency and core technology keywords (AI, cybersecurity, cloud, semiconductors, software, etc.) to pick the top 5 stories.
- **Grounded AI Summarization**: Uses `google-genai` (`gemini-3.5-flash-lite`) with Pydantic structured output (`DailyTechDigest`) and strict source-URL validation so no news or links are fabricated.
- **Social Media Content Generation**: Generates 3 ready-to-use social media post ideas across platforms (e.g., LinkedIn, X/Twitter, Instagram) with hashtags.
- **Windows-Ready Output**: Configures UTF-8 console output for clean rendering in Windows PowerShell and Command Prompt.

---

## Technologies Used

- **Python 3.12+**
- **Google Gemini API** (`google-genai` SDK, `gemini-3.5-flash-lite`)
- **Pydantic** (structured JSON schema validation)
- **feedparser** (RSS/Atom feed parsing)
- **requests** (HTTP fetching with timeouts and status checks)
- **python-dotenv** (secure `.env` secret loading)

---

## Project Structure

```text
Daily-Trends-Digest-Agent/
├── main.py             # Entry point: loads .env, orchestrates fetching & AI digest, prints output
├── rss_fetcher.py      # Fetches 6 RSS feeds, cleans HTML, deduplicates, and selects top 5 articles
├── ai_summarizer.py    # Calls Google Gemini API using google-genai with Pydantic structured output
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template (placeholder only)
├── .gitignore          # Excludes .env, .venv/, __pycache__/, and OS/IDE files from Git
└── README.md           # Project documentation and setup guide
```

---

## Installation & Setup (Windows)

### 1. Prerequisites
- **Python 3.12 or higher** installed on Windows.
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/apikey).

### 2. Clone the Repository
```powershell
git clone https://github.com/Mahendiran-S/Daily-Trends-Digest-Assistant.git
cd Daily-Trends-Digest-Assistant
```

### 3. Create and Activate a Virtual Environment
Open **PowerShell** inside the project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> **Tip:** If Windows PowerShell blocks `Activate.ps1` with an execution policy error, either run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once, or invoke Python directly via `.\.venv\Scripts\python.exe` without activating.

### 4. Install Dependencies
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5. Configure Your Gemini API Key
Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace `your_gemini_api_key_here` with your real Gemini API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

> **Security Note:** Never commit `.env` or paste real API keys into `.env.example` or source code. `.gitignore` excludes `.env` and `.venv/` automatically.

---

## How to Run on Windows

Run the application from PowerShell or Command Prompt:

```powershell
.\.venv\Scripts\python.exe main.py
```

---

## Sample Terminal Output

```text
[1/3] Fetching technology news from RSS feeds...
[2/3] Collected 130 articles, removed 0 duplicates, selected top 5 stories.
[3/3] Generating AI digest with Google Gemini (gemini-3.5-flash-lite)...

========================================================================
  DAILY TRENDS DIGEST AGENT  |  December 04, 2026
========================================================================
  Feeds succeeded : 6/6
  Articles fetched: 130 (Duplicates removed: 0)
  Selected top    : 5 articles
  AI Model        : gemini-3.5-flash-lite
========================================================================

5-BULLET DAILY TECHNOLOGY NEWS DIGEST
------------------------------------------------------------------------

1. Nvidia CEO Jensen Huang testifies before Senate Banking Committee on national security
   Nvidia CEO Jensen Huang spent about three hours facing questions from lawmakers regarding national security, AI chip smuggling to China, and personal associations. This hearing highlights the growing government scrutiny facing major artificial intelligence leaders over geopolitics and supply chain oversight.
   Source: https://www.theverge.com/tech/1049951/jensen-huang-congress-testimony-biggest-moments

2. Google shares updates on keeping HTTPS connections safe in Chrome
   Google published new details on how it maintains secure browsing standards and protects HTTPS connections for users worldwide. This ongoing effort is crucial for safeguarding everyday web traffic against interception and cyber threats.
   Source: https://blog.google/security/keeping-https-connections-safe-in-chrome/

3. Vibe-coding startups integrate advertising for growth while facing spam risks
   AI coding platforms like Google-backed Emergent and Replit are now integrating Google Ads to help users attract customers and grow their applications. While this opens new monetization avenues, it also raises concerns about potential spam flooding the ecosystem.
   Source: https://techcrunch.com/2026/12/03/vibe-coding-startups-look-to-advertising-for-growth-but-spam-risks-loom/

4. Tech giants sound urgent alarm urging an immediate shift to post-quantum encryption
   Major tech companies including Anthropic, OpenAI, and Microsoft are warning the industry to adopt post-quantum encryption right away. Preparing for future quantum computing threats ensures that modern digital security remains unbreakable down the road.
   Source: https://www.wired.com/story/openai-and-anthropic-among-those-to-sound-big-alarm-over-global-cyber-security/

5. Jensen Huang explains Nvidia's June 2025 ban on Megaspeed over chip smuggling concerns
   Jensen Huang told lawmakers that Nvidia cut off Malaysian data center operator Megaspeed in June 2025 after the company blocked equipment inspections. The move underscores Nvidia's efforts to prevent unauthorized AI chip shipments to restricted regions.
   Source: https://techcrunch.com/2026/12/03/huang-explains-why-nvidia-banned-megaspeed-in-june-2025/


3 CREATIVE SOCIAL MEDIA POST IDEAS (FOR A TECH BRAND)
------------------------------------------------------------------------

Idea 1 [LinkedIn]
   Quantum computing is coming faster than you think, and the race to secure our digital future is officially underway. Major AI leaders are sounding the alarm—is your tech stack ready for post-quantum encryption?
   #CyberSecurity #QuantumComputing #TechNews #Encryption

Idea 2 [X/Twitter]
   AI coding platforms are entering a new frontier by integrating advertising for user growth. How do we balance rapid monetization with the risk of spam? Let's discuss.
   #AI #Startups #TechTrends #Coding

Idea 3 [Instagram]
   From congressional hearings on semiconductor supply chains to new updates keeping Chrome browsing safe, tech governance is heating up globally. Swipe to stay informed on today's biggest tech headlines!
   #TechUpdate #Innovation #Nvidia #WebSecurity

========================================================================
  Digest generated successfully!
========================================================================
```

---

## Error Handling

- **Missing or Placeholder API Key**: Validates `GEMINI_API_KEY` before making network or API calls and prints clear setup steps.
- **RSS Timeouts & Network Errors**: Each feed has a 10-second timeout; `requests.Timeout`, `ConnectionError`, `HTTPError`, and XML parse errors are caught per feed so remaining feeds still succeed. If all feeds fail, the app exits cleanly.
- **Empty RSS Feeds**: Feeds with no valid entries are safely skipped with a warning.
- **Gemini API Errors**: Catches `google.genai.errors.APIError` and network exceptions, providing clear, actionable messages for authentication (`401`/`403`), quota/rate limits (`429`), invalid model IDs (`404`), and temporary service outages (`500`/`503`).

---

## Screenshots

> Add genuine screenshots of your terminal output after running `python main.py`:

- **Terminal Digest Output**: `<!-- Add screenshot path here, e.g., docs/screenshots/digest-output.png -->`
- **Social Media Ideas Output**: `<!-- Add screenshot path here, e.g., docs/screenshots/social-ideas.png -->`

---

## GitHub Repository

- **Repository URL**: [https://github.com/Mahendiran-S/Daily-Trends-Digest-Assistant](https://github.com/Mahendiran-S/Daily-Trends-Digest-Assistant)
- **Author**: Mahendiran S
