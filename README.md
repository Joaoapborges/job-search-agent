# Job Search Agent

AI-powered agent for searching, filtering and ranking job and internship opportunities.

## About

This project is developed as part of the Artificial Intelligence course at ISLA Gaia.

The goal is to recommend job opportunities according to the user's profile and preferences.

## Technologies

- Python
- ITJobs API
- Scikit-learn
- TF-IDF and Cosine Similarity
- Sentence Transformers (planned)
- Unittest

## Installation

```bash
pip install -r requirements.txt
```

To use the ITJobs API, create a `.env` file in the project root:

```env
ITJOBS_API_KEY=your_api_key
```

## How to Run

Using synthetic data:

```bash
python -m src.main --fonte sintetica
```

Using real data from ITJobs:

```bash
python -m src.main --fonte itjobs
```

## Features

- Synthetic dataset with 40 job offers.
- Real job offers retrieved from ITJobs.
- Data normalization and text preparation.
- Filtering by location, seniority and work model.
- Keyword-based seniority identification.
- Ranking using TF-IDF and Cosine Similarity.

## Testing

```bash
python -m unittest discover -s tests -v
```

Currently, all 27 automated tests pass.

## Next Steps

- Semantic similarity using Sentence Transformers.
- Agent planning, memory and tools.
- Error recovery.
- Comparison using Precision@5 and nDCG@5.

## Status

Initial prototype completed. Project in development.