# Job Search Agent

A project developed for the Artificial Intelligence course at ISLA Gaia.

The goal is to help users find job and internship opportunities based on their interests, skills and preferences.

## Features

- Search real job offers using the ITJobs API.
- Use synthetic data for testing.
- Search multiple terms and remove duplicate offers.
- Filter by location, seniority and work model.
- Rank offers using TF-IDF and Cosine Similarity.
- Simple web interface using Streamlit.

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

To use the ITJobs API, create a `.env` file in the project root:

```env
ITJOBS_API_KEY=your_api_key
```

## How to Run

Start the web application:

```bash
python -m streamlit run app.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

All 28 automated tests passed in the latest test run.

## Next Steps

- Semantic similarity using Sentence Transformers.
- Agent planning, memory and error recovery.
- Comparison and evaluation of both ranking methods.

## Status

Initial prototype completed. Project in development.