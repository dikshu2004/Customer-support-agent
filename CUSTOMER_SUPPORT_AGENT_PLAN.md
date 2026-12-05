# Customer Support Agent — Project Plan

## Goal

Build a learning demo of a customer support agent for a fictional electronics shop. Customers can ask about orders, electronics products, or store policies. The app shows a service request ID and the agent’s answer.

We will use made-up customer, order, and store information. This is a learning demo with good engineering practices. It is not a live service for real customers.

## Technologies we agreed to use

| Part | Technology | What it does |
| --- | --- | --- |
| Website | React + TypeScript | Shows the support form, request ID, status, and answer |
| Backend API | Python + FastAPI | Receives the website request and sends back the result |
| Agent flow | Python + LangGraph | Chooses which steps to use to answer the customer |
| AI model provider | Groq API | Provides the language model used by LangGraph; we plan to start on Groq's free plan and check its limits |
| Main database | PostgreSQL | Stores made-up customers, products, orders, and support requests |
| Vector search | pgvector | Finds useful passages in store policies and FAQs |
| Document search method | RAG | Finds store information before the agent writes an answer |

FastAPI and LangGraph will be in the same Python backend. The website will use TypeScript.
We will connect to Groq directly; OpenRouter is not needed. We will choose the exact Groq model later after checking its tool-calling support and current limits.

## What the first version will do

The shop is **North Electronics Store**, a made-up shop selling phones, laptops, headphones, chargers, and accessories. The customer can:

1. Ask where an order is.
2. Ask whether an order can be returned.
3. Ask about shipping, returns, or payment rules.
4. Give more information if the request is unclear.
5. Get a clear message when a person needs to help.

Each request will have an ID and a status. The agent will look up exact order details in PostgreSQL. It will search policy and FAQ documents with pgvector. It will not make up missing facts.

The first version will explain whether a return is allowed, but it will not issue a refund, cancel an order, or change an order. Product recommendations and real store connections are outside the first version.

## Stage 1 — Agreed demo brief

### Example customer questions

- “Where is my order?” — look up the order and explain its status.
- “Can I return my headphones?” — check the order and return policy, then explain whether it is eligible. Do not start a return or refund.
- “How long does shipping take?” — search the store FAQ and explain the matching rule.
- “Can I return this?” — if the order details are missing, ask for the needed information.
- “I have a problem that isn’t covered here.” — explain that human support is needed.

### What a successful demo does

- Give every submitted support request a service request ID and a clear status.
- Use database records for order facts and the written store policy for return decisions.
- Use the policy search for FAQ answers.
- Ask for missing details or hand off when the available information is not enough.
- Never invent an order status or promise a refund or order change.

All example customer and order information will be fictional.

## How a request moves through the app

1. The customer types a question in the React website.
2. React sends the message to FastAPI.
3. FastAPI creates a service request ID for a new support conversation, then gives the message and ID to LangGraph.
4. LangGraph decides whether to look up an order, search a policy, ask a follow-up question, or say that human support is needed.
5. FastAPI returns the service request ID, status, answer, and any policy source names to React.
6. React shows the result. If the customer replies, React sends the new message with the same request ID so the conversation can continue.

The AI will use specific lookup and search actions. It will not have unrestricted access to the database.

### Stage 2 design proposal

The website and backend will use two simple API actions:

- **Start a support request:** React sends a message to `POST /api/support-requests`. FastAPI creates the service request ID.
- **Continue a request:** React sends another message to `POST /api/support-requests/{request_id}/messages`. It uses the same ID for the same conversation.

For each message, FastAPI returns:

- `request_id` — the ID shown to the customer.
- `status` — `answered`, `needs_information`, or `human_support`.
- `reply` — the text shown to the customer.
- `sources` — optional names of policy or FAQ documents used for the answer.

The first version will wait for LangGraph to finish and then return the answer in one response. The website can show a loading spinner while it waits. Later, we can add live streaming if it is useful.
 ### stage 3 :setup the project(done)
 Create the React website and Python backend. Make sure the website can send a message to FastAPI and get a basic reply.

**Result:** The website and backend can communicate.
### Stage 4 — Add the made-up shop data(done)
Create the database tables and sample customers, products, orders, deliveries, and support requests.

## Stage 5: RAG Implementation — Completed

### 1. RAG document preparation — Completed

Created and tested the document-loading and chunking pipeline.

**Knowledge base documents:**
- `payment_policy.md`
- `return_policy.md`
- `shipping_policy.md`
- `store_faq.md`
- `warranty_policy.md`

**RAG files created:**
- `backend/rag/__init__.py`
- `backend/rag/document_loader.py`
- `backend/rag/chunker.py`
- `backend/rag/embeddings.py`
- `backend/rag/vector_store.py`

**Document loader:**
- Reads Markdown documents from `backend/knowledge_base`.
- Extracts document content and source filename.
- Tested successfully: 5 documents loaded.

**Chunker:**
- Chunk size: 400 characters.
- Overlap: 50 characters.
- Stores content, source filename, and chunk index.
- Tested successfully: 11 chunks generated.

### 2. PostgreSQL and pgvector setup — Completed

**Target database environment:**
- PostgreSQL version: 18.6
- PostgreSQL 19: Left untouched.
- pgvector version: 0.8.7

**Build environment:**
- Visual Studio Community 2026.
- MSVC C++ Build Tools.
- Windows 11 SDK.
- Developer PowerShell configured for x64.

**pgvector installation process:**
1. Downloaded the official pgvector v0.8.7 source from GitHub.
2. Built it using `nmake /F Makefile.win`.
3. Installed it using `nmake /F Makefile.win install` in Administrator PowerShell.
4. Installed the extension files into PostgreSQL 18.

**Verification completed:**
- PostgreSQL recognizes the `vector` extension.
- pgvector enabled in the North Electronics Store project database.
- Vector literal test successful.
- Cosine distance operator (`<=>`) test successful.

### 3. Knowledge base database table — Completed

Created the `knowledge_base` table in the North Electronics Store database.


Verified the table columns using `information_schema.columns`.

### 4. Embedding model selection and implementation — Completed

**Selected model:**

`sentence-transformers/all-MiniLM-L6-v2`

**Model details:**
- Provider/library: Sentence Transformers.
- Runs locally on the backend machine.
- Free and open-source.
- Output dimensions: 384.
- Compatible with the PostgreSQL `VECTOR(384)` column.
- Used for both document embeddings and customer-question embeddings.

**Python package:**
- `sentence-transformers` installed in the backend virtual environment.
- Installed version: 6.3.0.
- Model downloaded and loaded successfully.
- Generated embedding dimensions verified: 384.

**Implementation:**

Created `backend/rag/embeddings.py`.

Implemented `generate_embedding(text)` to convert text into a 384-dimensional embedding and return it as a Python list.

**Testing completed:**
- Model loading test passed.
- Embedding generation test passed.
- Output type verified as a Python list.
- Embedding dimensions verified as exactly 384.

### 5. PostgreSQL Python connection — Completed

Created `backend/database.py` to connect the Python backend to PostgreSQL.

**Configuration:**
- Database connection settings stored in the root `.env` file.
- Environment variables loaded using `python-dotenv`.
- PostgreSQL connection implemented using Psycopg.
- Psycopg and psycopg-binary version 3.3.9 installed.

**Verification completed:**
- Python successfully connected to the `north_electronics_store` database.
- `.env` is correctly ignored by Git.

### 6. Vector storage and document ingestion — Completed

Created the `knowledge_base` table with pgvector support.

Implemented `store_chunks()` in `backend/rag/vector_store.py`.

**Ingestion process:**
1. Load the five knowledge-base documents.
2. Split documents into 11 chunks.
3. Generate a 384-dimensional embedding for every chunk.
4. Insert chunk content, source filename, chunk index, and embedding into PostgreSQL.

**Verification completed:**
- All 11 chunks successfully inserted.
- Database records verified using SQL.
- All stored embeddings verified to have 384 dimensions.

### 7. Semantic search and retrieval — Completed

Implemented `search_similar_chunks()` in `backend/rag/vector_store.py`.

**How semantic search works:**
1. Receive a customer's question.
2. Generate an embedding for the question using the same Sentence Transformer model.
3. Compare the question embedding with stored document embeddings.
4. Use pgvector's cosine distance operator (`<=>`) to find the closest matches.
5. Return the three most relevant chunks, including their content, source, chunk index, and distance.

**Testing completed:**

Created and successfully ran `backend/test_search.py`.

Test question:

"Can I return my headphones after 5 days?"

**Search results:**
- First result: `return_policy.md`
- Second result: `store_faq.md`
- Third result: `store_faq.md`

The search successfully retrieved the relevant return policy, including the rule that products can be returned within 7 days of delivery, provided they are in their original condition.

**Result:**
The complete RAG retrieval pipeline is implemented and tested. The backend can find relevant store policy and FAQ information from PostgreSQL using semantic search.

### Stage 5 final result

The backend can load store documents, split them into chunks, generate embeddings, store them in PostgreSQL using pgvector, and retrieve relevant information for customer questions.

<badge>Stage 5 completed</badge>

## Next step

**Stage 6 — Build the LangGraph agent flow**

Connect the RAG retrieval system to the Groq-powered LangGraph agent.

We will implement the agent steps for:
- Understanding the customer's question.
- Looking up order details in PostgreSQL when required.
- Searching policies and FAQs using the completed RAG system.
- Asking for missing information.
- Handing off requests that require human support.
- Generating grounded answers without inventing facts.

We will check Groq model tool-calling support and current free-plan limits before selecting the exact model.

We will continue step by step, explaining each concept before writing code.


.

#### 5. Next tasks

1. Allow `sentence-transformers` installation to finish.
2. Load `sentence-transformers/all-MiniLM-L6-v2`.
3. Verify that the generated embedding contains exactly 384 dimensions.
4. Implement and test `backend/rag/embeddings.py`.
5. Connect the embedding pipeline to the PostgreSQL `knowledge_base` table.
6. Generate embeddings for all 11 chunks.
7. Store the chunks and embeddings in PostgreSQL.
8. Implement vector similarity retrieval.
9. Connect retrieval results to the Groq-powered agent.

**Current checkpoint:** pgvector is installed and working, the knowledge-base table exists, and the embedding model has been selected. Embedding generation and database ingestion are still pending.

**Result:** The agent has safe sample data to look up.

# Stage 6 — LangGraph Agent

## Status: Working — Core Implementation Completed

Implemented and tested the LangGraph-based Customer Support Agent. The main routing, database lookup, RAG retrieval, and response generation paths are functioning.

### 1. Completed Implementation

- Built the LangGraph agent workflow.
- Implemented intent-based routing using `route_by_intent()`.
- Added routing for:
  - `order_tracking` → `order_lookup`
  - `return_policy` → `policy_search`
  - `shipping_policy` → `policy_search`
  - `human_support` → `human_handoff`
  - Other intents → `policy_search`
- Integrated order lookup with the database.
- Integrated RAG-based policy retrieval using PostgreSQL and pgvector.
- Integrated embedding generation using Sentence Transformers.
- Connected retrieval and response generation within the agent workflow.

### 2. Completed Testing

Tested the following customer queries:

| Test case | Result |
|---|---|
| Order tracking | Passed — DB lookup and response work |
| Return policy | Passed — Correct 7-day and 48-hour rules |
| Shipping policy | Passed — Does not invent missing delivery timelines |
| Damaged product | Passed — Routes to human support |
| Payment methods | Passed — Does not invent unspecified payment methods |

### 3. RAG Retrieval Testing

Created and executed `test_search.py` to evaluate semantic retrieval.

Tested queries:
- How long does shipping take?
- What payment methods do you accept?
- Can I return my headphones?
- What is the warranty period?
- What should I do if my product is damaged?

**Observations:**
- Embedding generation works.
- PostgreSQL + pgvector similarity search works.
- Expected policy documents rank first for all five test queries.
- Some irrelevant or partially relevant chunks also appear in the results.
- The search uses cosine distance (`<=>`).
- Lower cosine distance indicates a better match.
- The test explicitly uses `limit=5`, overriding the function's default `limit=3`.

### 4. Current Retrieval Implementation

Function: `search_similar_chunks()` in `backend/rag/vector_store.py`

- Converts query embeddings into vector-compatible text.
- Executes cosine-distance search against the `knowledge_base` table.
- Orders results by ascending cosine distance.
- Returns content, source, chunk index, and distance.
- Uses a configurable `limit` parameter.

### 5. Environment Observation

Encountered an OpenBLAS memory allocation error while running retrieval tests.

- System RAM usage was approximately 93.2%.
- Limited OpenBLAS and OMP threads to one in PowerShell.
- The retrieval test subsequently executed successfully.
- Hugging Face unauthenticated request warning appeared, but model loading succeeded. Authentication is optional for the current use case.

---

## Remaining Work — Stage 6

These are pending validation and improvements, not blockers for the completed core implementation.

1. Test missing order information.
2. Test unclear or ambiguous customer questions.
3. Test follow-up conversation context.
4. Verify request ID and order status handling.
5. Evaluate retrieval precision and irrelevant chunk retrieval.
6. Investigate and introduce a similarity threshold based on actual evaluation results, if needed.
7. Evaluate whether source-based filtering would improve retrieval.

### Future Optimization (Not Required to Move Forward)

- Experiment with Top-K values.
- Evaluate similarity thresholds using actual retrieval results.
- Improve retrieval precision without unnecessarily restricting document sources.
- Revisit chunk size and overlap if evaluation indicates a problem.

**Current Verdict:** Stage 6 core implementation is working. Main agent routing, database integration, semantic retrieval, and response generation have been tested successfully. Remaining tasks focus on edge-case validation and retrieval optimization.
## Project stages — 10 stages, ending with deployment

### Stage 1 — Decide what the demo should do — complete
We chose North Electronics Store, the first-version questions, and what the agent can and cannot do.

**Result:** The agreed demo brief above.

### Stage 2 — Plan how the parts connect — proposed
Agree on the request flow and the API shape described above.

**Result:** A clear map of how messages, request IDs, statuses, answers, and source names move between the app parts.

### Stage 3 — Set up the project
Create the React website and Python backend. Make sure the website can send a message to FastAPI and get a basic reply.

**Result:** The website and backend can communicate.

### Stage 4 — Add the made-up shop data
Create the database tables and sample customers, products, orders, deliveries, and support requests.

**Result:** The agent has safe sample data to look up.

### Stage 5 — Add policy and FAQ search
Prepare a few store policies and FAQs. Build a process that stores them in pgvector so questions can find the right passages.

**Result:** The backend can find useful store rules for a customer question.

### Stage 6 — Build the LangGraph agent flow
Add steps for understanding the question, looking up an order, searching policies, asking for missing details, and handing off when needed.

**Result:** The agent follows a clear path and gives answers based on the available data.

### Stage 7 — Finish the website experience and frontend work — Completed

Implemented the **North Electronics Support** React + TypeScript frontend (`frontend/`):

- **Navigation & Branding:** Built `Navbar` (`Customer Support` as default landing route, `Home`, `Shop`, cart/account preview popovers), `NorthSupportLogo` component, matching `frontend/public/favicon.svg`, and a footer `Contact Us` section with a direct `mailto:dikshasomwanshi24@gmail.com` link.
- **Customer Support Interface (`frontend/src/pages/Support.tsx`):**
  - Centered support chat workspace (`RequestStatus`, `ChatWindow`, `ChatMessage`, `ChatInput`, `LoadingIndicator`).
  - Chronological conversation log with welcome message, right-aligned customer messages, and left-aligned assistant messages.
  - Suggested question buttons (`Where is my order?`, `Can I return my product?`, `How long does shipping take?`, `What payment methods do you accept?`).
  - Copyable support `request_id` badge, status display (`Answered`, `Needs Information`, `Human Support`, `Ready`), policy `Sources` chips, `New request` reset button, loading indicator, and `role="alert"` error banner with `Retry` and `Dismiss`.
- **Storefront Catalog (`frontend/src/pages/Home.tsx`):** Minimalist `Home` / `Shop` view with `ProductGrid` and `ProductCard` across `Smartphones`, `Laptops`, `Headphones`, and `Accessories`, backed by `frontend/src/data/products.ts` and `frontend/src/types/product.ts` (decoupled from UI for future PostgreSQL integration) with `Ask support` links.
- **API Integration Layer (`frontend/src/services/supportApi.ts` & `frontend/src/types/support.ts`):** Isolated `POST /api/support-requests` and `POST /api/support-requests/{request_id}/messages` calls while maintaining the active `request_id` across follow-up messages.
- **Verification:** `npm run build` (`tsc -b && vite build`) and `npm run lint` (`eslint .`) both passed cleanly.

**Result:** A customer can use the main support flows through a clean, responsive website ready for full FastAPI backend testing.

### Stage 8 — Make the app easier to understand and recover
Add useful logs, request tracking, input checks, and clear behavior when something goes wrong.

**Result:** We can follow a request through the system and understand failures.

### Stage 9 — Check the example questions
Try the planned order, return, policy, unclear, and handoff examples. Fix problems we find.

**Result:** The main demo cases behave as expected.

### Stage 10 — Deploy the demo
Prepare the app for online use. Choose a place to host it, set the required environment values safely, deploy the website and backend, connect the database, and check the deployed demo.

**Result:** The learning demo is available at an online address.

We will choose the hosting service and deployment setup when we reach this stage. Hosting accounts or paid services are not assumed.

## How we will work

We will work through the stages in order. Before writing code for each part, I will explain what it is, why we need it, and what it will teach you. We will discuss choices before moving ahead.

## Next step

Stage 1 is complete. Stage 2 has a proposed message flow and API shape above. After we agree on it, we can move to Stage 3 and build the basic connection. Before writing code, we will explain what it will do and why.

