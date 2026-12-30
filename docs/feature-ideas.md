# FileQuery — Feature Ideas to Compete with NotebookLM, Petal, Keeper AI and Others

Effort key: **S** = days, **M** = 1–2 weeks, **L** = multi-week.
Code references are to the current repo layout (`backend/src/features/...`, `frontend/features/...`).

---

## 1. Where FileQuery stands today

| Capability | FileQuery | NotebookLM | Petal | Keeper AI* |
|---|---|---|---|---|
| Project-scoped knowledge bases | ✅ (max 3) | ✅ | ✅ | ✅ |
| Hybrid search + reranking | ✅ | ✅ | ? | ? |
| Source citations | ⚠️ chips only | ✅ inline, with passage | ✅ | ✅ |
| Streaming answers | ❌ | ✅ | ✅ | ✅ |
| PDF / DOCX / TXT / MD / CSV | ✅ | ✅ | ✅ | ✅ |
| Scanned PDFs, images (OCR) | ❌ | ✅ | ✅ | ✅ |
| Web URLs, YouTube, Drive | ❌ | ✅ | partial | partial |
| Audio / video sources | ❌ | ✅ | ❌ | ❌ |
| Summaries, FAQs, study guides | ❌ | ✅ | ✅ | ✅ |
| Audio overviews (podcast) | ❌ | ✅ | ❌ | ❌ |
| Notes / saved answers | ❌ | ✅ | ✅ | ✅ |
| Sharing / collaboration | ❌ | ✅ | ✅ | ✅ |
| Export | ❌ | partial | ✅ | ✅ |
| Per-source toggling | ❌ | ✅ | ✅ | ? |

\*Competitor columns are from general product knowledge and should be re-checked before any marketing claims.

**Already built (not repeated below):** query rewriting, vector + full-text hybrid search with RRF, Cohere reranking, similarity threshold, heading-aware chunking, rate limits, demo mode, RAG eval set.

---

## 2. Source ingestion

| Idea | Why it matters | Effort | Touches |
|---|---|---|---|
| **OCR for scanned PDFs and images** (Textract, or Bedrock vision model) | Scans, receipts and screenshots are a top real-world input; today they extract as empty | M | `file_extraction_service.py`, upload type allow-list |
| **Web URL import** (fetch, readability-extract, ingest) | NotebookLM's most-used non-file source | S–M | new extractor + `file_routes.py` |
| **YouTube / video transcripts** | Lectures and talks; transcript fetch is cheap | M | new extractor |
| **Audio upload + transcription** (Amazon Transcribe) | Meetings, voice notes, interviews | M | Lambda worker, extractor |
| **PPTX, XLSX, EPUB, RTF, HTML** | Closes the "my file type isn't supported" gap | S each | extractor + chunking |
| **Google Drive / Notion / Dropbox connectors** | Removes the download-then-upload step | L | OAuth, sync job |
| **Paste text / quick note as a source** | Zero-friction way to add context | S | new route, reuse chunking |
| **Re-sync and versioning** (replace a file, keep history) | Docs change; stale answers erode trust | M | `file_service.py`, chunk invalidation |
| **Folders / tags inside a project** | Organisation once projects hold many files | M | schema + UI |

## 3. Answer quality and trust

| Idea | Why it matters | Effort | Touches |
|---|---|---|---|
| **Inline numbered citations `[1]`** mapped to sources | The signature NotebookLM feel; makes answers verifiable at a glance | M | prompt in `chat_service.py`, markdown renderer |
| **Cite only chunks actually used** (not all top 5) | Currently every answer shows 5 sources even if 1 was used; hurts credibility | S–M | `chat_service.py`, `citations` |
| **Page-level citations and in-document viewer with highlighting** | Click a citation, land on the exact passage in the PDF | L | store page numbers at extraction, PDF viewer component |
| **Multi-query / query expansion** | Better recall on vague questions (from your `TODO`) | S–M | `chat_service.py` |
| **MMR (diversity)** | Fewer near-duplicate chunks in context | S | retrieval step |
| **Parent/child retrieval** | Search small, answer from larger sections | M | `file_processing_service.py`, schema |
| **Contextual chunking** (prepend doc/section summary before embedding) | Large retrieval-accuracy gain on long docs | M | `embedding_service.py` |
| **Structured CSV/XLSX querying** (text-to-SQL or pandas tool) | "Total revenue by month?" can't be answered from text chunks | L | new tool path in chat |
| **Agentic RAG** (model chooses to re-search, compare docs, call tools) | Handles multi-hop questions: "compare file A and B" | L | chat orchestration |
| **Confidence / "not found" explanation** | Say *why* nothing matched and suggest rephrasing | S | refusal handling |
| **Eval dashboard** built on `rag_eval.json` | Prove quality improvements to users and yourself | M | `test_rag_eval.py` + small UI |

## 4. Chat experience

| Idea | Why it matters | Effort | Touches |
|---|---|---|---|
| **Streaming responses** (SSE) | Biggest perceived-speed win; current `sendMessage` is synchronous | M | `chat_routes.py`, `frontend/features/chat` |
| **Suggested questions** after upload and after each answer | Cold-start help; NotebookLM does this on open | S | one extra LLM call |
| **Toggle sources on/off per chat** | Ask about just two of ten files | M | filter in retrieval, UI checkboxes |
| **Multiple chat threads per project** | One endless thread gets unusable | M | `messages` gets a `thread_id` |
| **Edit / regenerate / delete messages** | Basic expectations | S–M | chat routes + UI |
| **Save answer to Notes** (pin) | Turns chat into a durable research notebook | M | new `notes` table |
| **@-mention a file** in the prompt | Fast scoping without toggles | S–M | prompt parser |
| **Answer style controls** (concise, detailed, ELI5, tone, language) | Cheap personalisation | S | system prompt options |
| **Multilingual answers and queries** | Titan/Nova handle it; expose it | S | prompt + UI |
| **Voice input / read-aloud** | Accessibility, mobile appeal | S–M | Web Speech API / Polly |

## 5. Generated outputs ("studio" features)

| Idea | Why it matters | Effort |
|---|---|---|
| **One-click summary** per file and per project | Expected on upload | S |
| **Briefing doc / FAQ / study guide** | NotebookLM staples | S–M |
| **Flashcards and quizzes** (with spaced repetition) | Strong student pull; shareable | M |
| **Timeline and glossary extraction** | Great for contracts, history, research | M |
| **Mind map / concept graph** | Visual differentiator | M–L |
| **Audio overview** (two-host podcast via LLM script + Polly) | NotebookLM's viral feature | L |
| **Report/slide generation** from selected sources | Moves FileQuery from Q&A to output | L |
| **Compare documents** (differences, conflicts, shared claims) | Strong use case for legal/finance | M |
| **Data extraction to table** (e.g. all dates, parties, amounts across files) | Keeper-style structured extraction; exportable to CSV | M |

## 6. Collaboration and sharing

| Idea | Why it matters | Effort |
|---|---|---|
| **Share project (view/chat) via invite** | Teams and classmates | M |
| **Public read-only link** to a project or a single answer | Growth loop; demo-able | M |
| **Comments and highlights** on sources and answers | Collaborative research | L |
| **Workspaces / teams** with roles | Needed to sell to organisations | L |
| **Activity log** | Auditability for teams | S–M |

## 7. Productivity and workflow

| Idea | Why it matters | Effort |
|---|---|---|
| **Export** answers/chats/notes to Markdown, PDF, DOCX | Frequently requested, low effort | S–M |
| **Global search across all projects** | Needed once users have many | M |
| **Saved prompts / templates** ("extract key obligations") | Repeatable workflows | S |
| **Email-to-project ingestion** | Forward docs in without opening the app | M |
| **Browser extension** (clip page to project, ask about current page) | Distribution channel | L |
| **Mobile-friendly PWA with share-sheet upload** | Phones are where documents arrive | M |

## 8. Platform and extensibility

| Idea | Why it matters | Effort |
|---|---|---|
| **Model picker** (Nova, Claude, Llama on Bedrock) | Quality/cost choice; marketing point | S–M |
| **Public REST API + API keys** | Developers embed FileQuery | M |
| **Webhooks** on "file processed" | Automation | S |
| **MCP server** exposing a project to AI clients | Timely differentiator; cheap relative to value | M |
| **Embeddable chat widget** for a project | Support/docs bots | M |
| **Self-host / bring-your-own-key option** | Privacy-conscious users | M |

## 9. Trust, accounts and monetisation

| Idea | Why it matters | Effort |
|---|---|---|
| **Account settings** (change password, delete account, export my data) | Currently only a theme toggle; also a compliance need | S–M |
| **OAuth login** (Google, GitHub) | Lower signup friction | S–M |
| **Plans and billing** (Stripe) replacing hard caps (3 projects, 40 msgs/month) | Needed to turn limits into revenue | M |
| **Usage meter** in UI | Makes limits understandable | S |
| **Privacy page and per-file hard-delete guarantee** | Trust, especially for sensitive documents | S |
| **Encryption at rest per user / customer-managed keys** | Enterprise and legal buyers | L |
| **Email verification and password reset** | Baseline expectation | S–M |

---

## 10. Suggested priority order

**Quick wins (do first):**
1. Streaming responses
2. Cite only used chunks + inline `[1]` citations
3. One-click summary and suggested questions
4. Export to Markdown/PDF
5. Source toggles per chat
6. Account settings, password reset

**Differentiators (next):**
1. OCR + image sources
2. Web URL and YouTube import
3. Notes / pinned answers
4. Page-level citations with in-viewer highlighting
5. Flashcards, quizzes and study guide
6. Structured CSV/XLSX querying and data-extraction tables

**Big bets (when the basics are solid):**
1. Audio overviews
2. Agentic RAG and cross-document comparison
3. Sharing, teams and billing
4. MCP server and public API
5. Connectors (Drive, Notion)

**Positioning idea:** NotebookLM is a free, general tool and Petal/Keeper-style apps target specific audiences. FileQuery could stand out by picking a lane (for example *contracts and reports with structured extraction and verifiable page-level citations*, or *students with flashcards and quizzes*) and building the 3–4 features above that serve it best, rather than matching every NotebookLM feature.
