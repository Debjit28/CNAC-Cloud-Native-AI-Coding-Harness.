# Core Functionalities Notes

## 1. HTTP Methods

| Method | Simple Meaning |
|---|---|
| GET | Data lena/read karna |
| POST | Naya data/request bhejna |
| PUT | Existing resource poora replace/update |
| PATCH | Existing resource ka ek part update |
| DELETE | Resource delete karna |

> For this project, mainly GET and POST matter initially.


## 2. Controller

Controller ka kaam request receive karna aur correct service ko dena hai.

Controller ko main business logic nahi karna chahiye.

Example:

User sends prompt
→ Frontend
→ POST /send_message
→ Controller
→ Service


## 3. Service / Business Logic

Service actual application ka kaam coordinate karega.

Example:

Controller
→ Run Service
→ Create Sandbox
→ Start Harness
→ Save Result
→ Delete Sandbox
→ Return Result


## 4. Sandbox

Sandbox ek temporary isolated environment hai jahan AI code execute karega.

Lifecycle:

Create
→ Work
→ Extract Result
→ Save Required Data
→ Destroy


## 5. Harness

Harness AI agent ko control karta hai.

Basic loop:

Ask LLM
→ LLM requests tool
→ Run tool in sandbox
→ Give result to LLM
→ Repeat
→ Done


## 6. Database

Database permanent structured information rakhega.

Examples:
- User
- Chat history
- Run information
- Status
- Messages
- Events
- Final result


## 7. Object Storage

Large files/workspace snapshots ke liye.

Possible future use:

Agent A stops
→ Save workspace
→ Destroy sandbox
→ Agent B starts
→ Restore workspace
→ Continue


## 8. Things I Need To Learn

- [ ] FastAPI routes
- [ ] Request/response
- [ ] Docker container lifecycle
- [ ] Python Docker SDK
- [ ] LLM tool calling
- [ ] Agent loop
- [ ] SSE
- [ ] Database basics
- [ ] Error handling