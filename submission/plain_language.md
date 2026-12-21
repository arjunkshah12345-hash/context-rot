# Plain-Language Guide for ISEF Judges

## 1. Plain-English Summary (~120 words)

To answer questions faster, AI systems often pre-read documents in separate chunks and save reusable "study notes" (a KV cache) to stitch together later. Imagine taking notes about "Jane Smith" alone in a room without knowing look-alike cousins named "Jane" or "Smith" will appear later—you would never write down what sets her apart. Testing three open language models on name-to-city lookups up to 30,000 tokens, reading everything fresh stayed 94–100% accurate, while isolated notes dropped to 28–50%. Showing a chunk about 25 lines of look-alike names restored up to 100% accuracy in controlled single-chunk tests. However, in realistic end-to-end tests where every chunk is cached without knowing the question, repairs—contrast prefixes, mean-shift corrections, and selective recomputation—still fell well short: recomputing 5–15% of tokens recovered essentially none of the gap, and even recomputing 50% recovered only about half (42–44% versus 69% for full reading).

## 2. 30-Second Spoken Pitch

> To run faster, AI systems often read documents in separate chunks and save a KV cache—a reusable set of memory notes from processing each word—to stitch together later. I found these saved notes fail when a document has look-alike names, dropping accuracy from 94–100% to 28–50%, because the notes were written without seeing those look-alikes. Showing look-alikes repaired single chunks in controlled tests, but in realistic end-to-end tests, the fixes I tried mostly failed—reaching at most 42% versus 69% for reading everything fresh.

## 3. Glossary

- **KV cache (Key–Value cache):** Saved internal "memory notes" an AI model creates while reading text so it can answer questions later without re-reading from scratch.
- **Full prefill:** Reading the entire document from start to finish in one pass, letting every word see every earlier word.
- **Isolated chunk encoding:** Precomputing a KV cache for one piece of text on its own, without seeing the rest of the document that will surround it later.
- **Look-alike entities (competitors):** Records in a document that are easy to confuse with the target—here, people who share the target's first name or last name.
- **Token:** A word or piece of a word that a language model reads as a single unit (about 250 tokens is roughly 25 short lines of names and cities).
- **Write time vs. read time:** *Write time* is when the AI creates its saved notes for a chunk; *read time* is when it looks up the answer to a question. Our tests show the damage happens at write time.
- **KV transplant:** A controlled experiment where one chunk's saved notes are swapped into an otherwise full-prefill cache to isolate what caused an error.
- **Contrast prefix:** A short list of synthetic look-alike names placed before a chunk during caching so the model writes more distinctive notes.
- **Query-agnostic:** A realistic caching setup where chunks are saved ahead of time without knowing what question a user will ask later.
- **Selective recomputation:** A repair method that re-reads a fraction of tokens (here, 5–50%) after stitching chunks together to try to fix missing cross-chunk context.
