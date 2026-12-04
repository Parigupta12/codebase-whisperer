# Codebase Whisperer

Team Null&Void (Aman Raj, Pari Gupta), HackIndia AgentVerse '26, problem statement PS-04.

Ask questions about a code repository and get answers where **every claim cites a file and line range, and a deterministic verifier checks the cited code**. If the retrieved code does not contain an answer, the system says **Unknown** instead of guessing.

## How it works

1. **Chunk**: Python's `ast` module splits each file into functions, methods and class headers, each with exact line numbers.
2. **Index**: chunks are embedded with OpenAI `text-embedding-3-small` (meaning search) and indexed with BM25 (keyword search).
3. **Retrieve**: the two rankings are merged with reciprocal rank fusion. Test, docs and example files count half so real source ranks first.
4. **Answer**: `gpt-5-nano` sees only the retrieved chunks and must return claims, each with a chunk id and an exact quote, or Unknown.
5. **Verify** (plain Python, no AI): the cited file must exist, the line range must be valid, the chunk must have been retrieved, and the quote must appear in the cited lines (whitespace ignored). Claims are labelled **Verified**, **Inferred** (real citation, quote not found) or **Unknown** (invalid citation).
6. **Show**: a React app displays each claim with its label and the cited code.

Demo repository: [marshmallow](https://github.com/marshmallow-code/marshmallow) (MIT licence), included under `data/marshmallow`.

## Run it

Needs Python 3.11+, Node 18+ and an OpenAI API key.

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`: set `OPENAI_API_KEY` and `LLM_MODEL=gpt-5-nano`.

Prebuilt chunks and embeddings are included in `data/`. To rebuild them:

```
python -m src.ingest.chunker data\marshmallow
python -m src.index.embed
```

Start the backend (terminal 1) and the frontend (terminal 2):

```
uvicorn src.app.api:app --port 8000
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Evaluation

52 questions on marshmallow (`eval/questions*.json`): 37 dev, used for tuning, and 15 held-out test, run once at the end. Gold answers are file plus symbol name. 17 questions are unanswerable, including plausible ones about methods that do not exist.

Retrieval (answerable questions only):

| Method | Dev Hit@5 | Dev MRR@10 | Test Hit@5 | Test MRR@10 |
|---|---|---|---|---|
| Dense only | 0.79 | 0.64 | 1.00 | 0.62 |
| BM25 only | 0.32 | 0.19 | 0.33 | 0.16 |
| Hybrid | 0.96 | 0.76 | 1.00 | 0.74 |

End to end with `gpt-5-nano`:

| Measure | Dev | Test |
|---|---|---|
| Answerable questions answered | 28/28 | 9/9 |
| Correct code cited | 24/28 | 9/9 |
| Citation validity (claims Verified) | 69/76 | 26/28 |
| Unanswerable questions refused | 9/9 | 6/6 |

Reproduce:

```
python -m eval.retrieval_eval dev
python -m eval.answer_eval dev
python -m eval.retrieval_eval test
python -m eval.answer_eval test
python -m tests.test_verifier
```

## Findings

- Keyword search alone was weak (Hit@5 about 0.2 to 0.3) until we removed filler words such as "what" and "does". Hybrid search then clearly beat dense-only on dev and ranked results higher on test.
- The first verifier compared quotes with whitespace collapsed to single spaces and marked some real quotes Inferred, because the model changed spacing around brackets. We made the comparison ignore all whitespace and allow `...` gaps. Invented tokens are still rejected (see `tests/test_verifier.py`).
- Model output varies slightly between runs, so small differences between runs are noise.
- Remaining non-Verified claims come from the model's formatting, not invented code: it sometimes cites a line range without a file path (the verifier refuses an ambiguous citation), writes a literal `\n` inside a quote, or changes a word in a quote. Resolving a bare line range to the unique retrieved chunk, and treating `\n` escapes as line breaks, are the obvious next fixes.
- The model occasionally cited a chunk with only a line range and no file path. After the evaluation runs reported above, we added a repair step that maps such a citation to the single retrieved chunk with that exact range (the quote must still be found in the file). The numbers above were measured before this change.

## Limitations

- Small evaluation (52 questions, one repository, written by us). Test numbers rest on 9 answerable and 6 unanswerable questions, so treat them as indicative.
- The stopword fix and the test-file weighting were chosen using dev results.
- The verifier proves a quote exists in the cited lines. It does not prove the sentence interprets the code correctly.
- Python repositories only.
- Not built: human-approved GitHub issue and PR actions through MCP, incremental sync, a second model judging faithfulness, and a personalised onboarding guide.