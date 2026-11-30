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

**Result:** The agent has safe sample data to look up.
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

### Stage 7 — Finish the website experience
Show the conversation, request ID, answer, and status. Add clear loading and error messages.

**Result:** A customer can use the main support flows through the website.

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
