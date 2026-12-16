   
# 🚀 CodeRank AI

A GitHub Repository Intelligence Dashboard built with Python and Streamlit.

CodeRank AI analyzes GitHub profiles and provides insights into repository statistics, programming languages, commit activity, and repository health.

## Features

- GitHub profile analysis
- Repository statistics (stars, forks, repositories)
- Programming language distribution
- Repository popularity visualization
- Commit activity analysis
- Repository health scoring
- README and description checks
- Repository inactivity detection

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly
- GitHub REST API
- Requests

## Installation

Clone the repository:

```bash
git clone https://github.com/adiicreates/coderank-ai.git
cd coderank-ai
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## GitHub API Authentication (Optional)

You can optionally create a GitHub Personal Access Token and add it to a `.env` file:

```env
GITHUB_TOKEN=your_github_token
```

Do not commit your `.env` file.

## Project Structure

```text
CodeRank-AI/
├── app.py
├── src/
│   ├── __init__.py
│   ├── analytics.py
│   └── github_api.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

## Current Limitations

- Analyzes public repositories.
- Fetches up to 100 repositories per profile.
- Fetches up to 100 commits per repository.
- Repository health score is a custom heuristic, not an official GitHub metric.
- AI-based analysis is not implemented yet.

## Future Improvements

- Monthly commit activity visualization
- Improved programming language detection
- Advanced repository quality analysis
- AI-powered repository insights
- Deployment and public access

## Author

**Aditya Choudhary**

GitHub: [@adiicreates](https://github.com/adiicreates)
 