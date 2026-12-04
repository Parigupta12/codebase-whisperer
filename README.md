# Codebase Whisperer

**Team Null&Void** (Aman Raj, Parikh Gupta) · HackIndia AgentVerse '26 (Supported by OpenAI) · Problem statement PS-04: The Codebase Whisperer

**Hosted demo:** https://codebase-whisperer-5kyr.onrender.com
(The free host sleeps when idle, so the first load can take about a minute. The demo's API credits expire on Dec 23, 2026; after that the page loads but answers are unavailable.)

Ask questions about a code repository and get answers where **every claim cites a file and line range, and a deterministic verifier checks the cited code**. If the retrieved code does not contain an answer, the system says **Unknown** instead of guessing.

## What makes it different from a general chatbot

- Every claim carries a citation (file, line range) and an exact quote from that code.
- A plain-Python verifier (no AI) opens the real file and checks the citation. Each claim is labelled **Verified**, **Inferred** or **Unknown**.
- The model only sees the code chunks retrieved for the question, and it must abstain when they do not answer it.
- The whole pipeline is measured on a held-out question set (see Evaluation).

## How it works

1. **Chunk**: Python's `ast` module splits each file into functions, methods and class headers, each with exact line numbers.
2. **Index**: chunks are embedded with OpenAI `text-embedding-3-small` (search by meaning) and indexed with BM25 (search by keywords).
3. **Retrieve**: the two rankings are merged with reciprocal rank fusion. Test, docs and example files count half, so real source code ranks first.
4. **Answer**: `gpt-5-nano` sees only the retrieved chunks and must return claims, each with a chunk id and an exact quote, or Unknown. Output is forced into a JSON schema.
5. **Verify**: the cited chunk must have been retrieved, the file must exist, the line range must be valid, and the quote must appear in the cited lines (whitespace ignored, `...` allowed to skip code). Labels:
   - **Verified**: all checks pass.
   - **Inferred**: the citation is real, but the quote was not found in it.
   - **Unknown**: the citation is invalid.
6. **Show**: a React app displays each claim with its label and the cited code.

Demo repository: [marshmallow](https://github.com/marshmallow-code/marshmallow) (MIT licence), included under `data/marshmallow`.

## Project layout

```
src/ingest/     loader and chunker
src/index/      embeddings
src/retrieve/   dense search and hybrid search
src/answer/     cited answer generation
src/verify/     citation verifier
src/app/        FastAPI backend (also serves the built frontend)
frontend/       React app (Vite)
eval/           question sets, evaluation scripts, saved results
tests/          verifier tests (no API needed)
scripts/        API check and smoke test
data/           demo repository, chunks, embeddings
```

## Run it locally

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

Start the backend (a built frontend is included, so this is enough):

```
uvicorn src.app.api:app --port 8000
```

Open http://localhost:8000.

To work on the frontend, run the backend as above, then in a second terminal:

```
cd frontend
npm install
npm run dev
```

and open http://localhost:5173. To rebuild the served page, run `npm run build` inside `frontend`.

## Evaluation

52 questions on marshmallow (`eval/questions*.json`): 37 dev questions used for tuning, and 15 held-out test questions that were run once at the end. Gold answers are a file path plus a symbol name, so they do not depend on line numbers. 37 questions are answerable and 15 are unanswerable. The unanswerable ones include plausible-sounding questions about things that do not exist, such as a `Schema.to_sql` method.

**Retrieval** (answerable questions only; Hit@5 is the share of questions where the correct chunk is in the top 5, MRR@10 rewards ranking it first):

| Method | Dev Hit@5 | Dev MRR@10 | Test Hit@5 | Test MRR@10 |
|---|---|---|---|---|
| Dense only (meaning) | 0.79 | 0.64 | 1.00 | 0.62 |
| BM25 only (keywords) | 0.32 | 0.19 | 0.33 | 0.16 |
| Hybrid | 0.96 | 0.76 | 1.00 | 0.74 |

**End to end** with `gpt-5-nano`:

| Measure | Dev | Test |
|---|---|---|
| Answerable questions answered | 28/28 | 9/9 |
| Correct code cited | 24/28 | 9/9 |
| Citation validity (claims labelled Verified) | 69/76 | 26/28 |
| Unanswerable questions correctly refused | 9/9 | 6/6 |

Cost: about 2,100 tokens per question (84,932 tokens for the 37 dev questions in one run).

Reproduce:

```
python -m tests.test_verifier
python -m eval.check_gold
python -m eval.retrieval_eval dev
python -m eval.answer_eval dev
python -m eval.retrieval_eval test
python -m eval.answer_eval test
```

Saved per-question results are in `eval/results/`.

## Findings

- **Keyword search needed cleaning.** BM25 alone scored only about 0.2 to 0.3 Hit@5 until we removed filler words such as "what" and "does". After that, hybrid search clearly beat dense-only on the harder dev questions (0.96 vs 0.79 Hit@5) and ranked the right chunk higher on the held-out test (MRR 0.74 vs 0.62).
- **The first verifier was too strict about whitespace.** It collapsed whitespace to single spaces, so real quotes were marked Inferred when the model changed spacing around brackets. We changed the comparison to ignore all whitespace and to allow `...` gaps. Invented text is still rejected (see `tests/test_verifier.py`).
- **Model output varies between runs.** Results moved by a claim or two between identical runs, so small differences are noise. We do not claim the whitespace fix improved the score.
- **Remaining non-Verified claims come from formatting, not invented code.** The model sometimes cites a line range without a file path, writes a literal `\n` inside a quote, or changes a word in a quote. The verifier is strict by design: it may wrongly reject a good claim, but it does not accept a fabricated one.
- **A citation repair was added after the evaluation.** When the model drops the file path, we map the citation to the single retrieved chunk with that exact line range (the quote must still be found in the file). The numbers above were measured before this change.

## Safety of the hosted demo

- The API key is stored only in the host's environment settings, never in the repository or the zip.
- The OpenAI project has a monthly budget limit, an allowlist of two models, and rate limits. The key is restricted to the two endpoints the app uses.
- The app caps questions per day and limits question length.
- Retrieved code is treated as data: the prompt tells the model to ignore any instructions that appear inside it.

## Limitations

- Small evaluation: 52 questions on one repository, written by us. The test numbers rest on 9 answerable and 6 unanswerable questions, so treat them as indicative, not conclusive.
- The filler-word list and the half weight for test and docs files were chosen using dev results.
- The verifier proves that a quote exists in the cited lines. It does not prove that the claim answers the question or interprets the code correctly. For example, a vaguely worded question can retrieve a related method and get Verified claims about the wrong code.
- Python only, and one repository.
- Not built: human-approved GitHub issue and pull-request actions through MCP, incremental sync, a second model judging faithfulness, and a personalised onboarding guide.
- Planned: importing any public GitHub repository from a URL, and a redesigned interface.

## Credits

Built with OpenAI models powering the application. marshmallow is MIT licensed; its licence file is in `data/marshmallow`.