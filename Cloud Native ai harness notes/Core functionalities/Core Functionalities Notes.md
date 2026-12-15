AI HARNESS - EASY NOTES (updated 15 Dec 2026)
=================================================================
Ye notes aasaan rakhe hain. Pehle upar ka hissa padho, baaki jab
zaroorat pade tab.


1. TUM KYA BANA RAHE HO (ek line)
-----------------------------------------------------------------
Ek program jisme tum AI ko kaam dete ho ("ye bug fix karo").
AI ek alag, safe kamre (Docker container) mein code likhta aur chalata
hai. Tum screen par live dekhte ho wo kya kar raha hai.
Kaam khatam hone par kamra hata dete hain.


2. BADE HISSE (6 cheezein)
-----------------------------------------------------------------
Frontend    = screen (HTML, CSS, JS). Task bhejta hai, steps dikhata hai.
Controller  = darwaza (FastAPI routes). Request leke Service ko deta hai.
Service     = manager. Run banata hai, harness ko chalata hai.
Harness     = AI ka loop. LLM se pucho -> tool chalao -> repeat.
Sandbox     = alag kamra (Docker). Agent ka code yahin chalta hai.
Storage     = yaadasht (DB). Steps aur result yahan save hote hain.
Bahar ki cheezein: LLM API, Docker, Database. (Ye tumhare code ke
"andar" nahi hain, tumhara code unhe call karta hai.)

  +----------+  <-->  +------------+  -->  +---------+  -->  +---------+
  | Frontend |        | Controller |       | Service |       | Harness |
  +----------+        +------------+       +----+----+       +----+----+
                                                |                 |
                                          +-----v------+    +-----+------+
                                          | Storage    |    |            |
                                          | (RunStore) |  +-v-------+ +--v-----+
                                          +-----+------+  | Sandbox | | LLM API|
                                                |         | (Docker)| |        |
                                          +-----v------+  +---------+ +--------+
                                          |  Database  |
                                          +------------+


3. EK RUN KAISE CHALTA HAI (sabse zaroori)
-----------------------------------------------------------------
GALAT: request ke andar poora agent chalana aur end mein "Return".
       (Agent 5 minute chalega, browser timeout ho jayega.)

SAHI: background job.
  1) POST /send_message aata hai
  2) Service run banata hai (status = queued), turant run_id lautata hai
  3) Background mein harness chalta hai (status = running)
  4) Har step DB mein save hota hai aur screen par stream hota hai (SSE)
  5) Khatam: result nikalo -> DB mein save -> sandbox destroy
     (status = done ya failed)
  6) UI GET /runs/{id} se final answer aur diff leta hai

Status: queued -> running -> done / failed (baad mein: paused)


4. KAHAN KYA RAHTA HAI (temporary vs permanent)
-----------------------------------------------------------------
  Container (Docker)  -> TEMPORARY. Run ke baad hata do.
  Database            -> PERMANENT. Sirf text:
       runs   : task, status, final answer, diff, error, time
       events : step-by-step trace
  (Container ki saari files DB mein nahi daalte. Diff kaafi hai.)

Teen alag cheezein (naam yaad rakho):
  RUN      = ek task ki poori koshish           -> DB
  SESSION  = ek AI model ki baatcheet           -> DB (events)
             (baad mein: model badle to naya session)
  SANDBOX  = temporary kamra jisme files hain   -> Docker
V1 mein bas Run aur Sandbox chahiye. Events mein model ka naam save karo.


5. INTERFACE (socket wali baat)
-----------------------------------------------------------------
Deewar ke socket ko parwah nahi ki usme TV lagi hai ya charger.
Interface = socket ka shape: "is cheez ke paas ye functions hone chahiye".

   class Sandbox:                     # rule: run() hona chahiye
       def run(self, cmd): ...
   class DockerSandbox(Sandbox): ...  # asli kamra
   class FakeSandbox(Sandbox):        # nakli kamra, tests ke liye
       def run(self, cmd): return "hi"
   def agent_loop(sandbox):           # loop ko nahi pata kaunsa kamra
       sandbox.run("echo hi")

Faayde: (1) Docker badalna aasaan (2) bina Docker ke test
        (3) har hissa apna hi kaam karta hai.

V1 MEIN ZAROORI NAHI: pehle sirf DockerSandbox likho (seedhi class).
Jab nakli version chahiye, tab interface nikalo (5 minute ka kaam).
Jahan bahar ki cheez hai, wahin baad mein interface lagta hai:
  Sandbox, RunStore (DB), LLMClient.

FakeLLM = nakli LLM jo pehle se likhe jawab deta hai.
Isse loop test hota hai bina internet/paise/rate limit ke.


6. DATABASE (2 tables)
-----------------------------------------------------------------
  RUNS  (ek row = ek task)
    id, task, status, model, final_message, diff, error,
    created_at, finished_at
  EVENTS  (ek row = ek step)
    id, run_id, seq (step ka number), type, payload (JSON), created_at
    type: llm_message / tool_call / tool_result / error

  - Har step usi waqt save karo (end mein nahi). Crash ho to bhi trace bache.
  - seq se order aur reconnect sahi rehta hai.
  - Bada output save karne se pehle chhota (truncate) kar do.
Pehle InMemoryStore (dict), phir SQLite, phir Neon.


7. OBJECT STORAGE / S3 (abhi nahi chahiye)
-----------------------------------------------------------------
= file ka dabba (Google Drive folder jaisa, program se).
  Bucket = dabba, Key = file ka naam (path jaisa).
  Upload: client.put_object(Bucket=..., Key=..., Body=...)
  Download: client.get_object(Bucket=..., Key=...)
  (boto3 library. Neon ke settings unke docs mein dekho.)

Rule: chhota text -> DB. Badi file -> object storage.
Tumhare paas V1 mein badi file hai hi nahi. AWS bilkul nahi chahiye.
Baad mein snapshot ke liye: pehle git diff (DB mein text) try karo.
Object storage tab jab binary/badi files ya lambi pause chahiye.


8. DOCKER vs KUBERNETES
-----------------------------------------------------------------
Docker = ek machine par containers.
   +----------- laptop -----------+
   | [agent1] [agent2] [agent3]   |   limit: itni hi RAM/CPU
   +-------------------------------+

Kubernetes = kai machines par, ek manager ke saath.
        [You: "100 agents chalao"]
                  |
          [Kubernetes manager]
         /        |         \
   [Node 1]   [Node 2]   [Node 3]      (har node par kuch agents)

5 shabd: Image (recipe) / Container (chalti cheez) / Pod (K8s ka
wrapper) / Job (ek baar chalao) / Node (machine).
Kubernetes SABSE LAST mein, jab Docker se parallel runs chal jayein.
Practice: "kind" (K8s Docker ke andar, free).


9. V1 MEIN KYA, KYA NAHI
-----------------------------------------------------------------
HAI:    ek run, Docker sandbox, FastAPI, harness loop, ek LLM provider,
        DB (pehle memory), live trace (SSE), simple UI.
NAHI:   login/users, alag chat history, object storage, snapshot/resume,
        model handoff, Redis, Kubernetes, kai agents ek saath,
        PUT/PATCH/DELETE.
API (5): POST /send_message, GET /runs, GET /runs/{id},
         GET /runs/{id}/events (SSE), GET /runs/{id}/diff


10. GALTIYAN JO BACHNI HAIN (V1 mein)
-----------------------------------------------------------------
- Server crash: run "running" par atka. -> start par purane runs ko
  failed mark karo, bache containers label se hatao.
- Double click: run do baar start. -> status sirf ek baar
  queued -> running ho.
- SSE reconnect: purane events DB se bhejo, phir live (seq se).
- Cleanup: destroy try/finally mein. Pehle result nikalo, save karo,
  tab destroy.
- Command latak jaye: har command par timeout, poore run par timeout.
- Loop ruke nahi: step limit (jaise 100).
- LLM ka kharab tool call: crash nahi, error model ko wapas bhejo.
- Bada output: truncate karo.
- Docker SDK blocking hai: thread mein chalao.
- Credit/limit khatam: seedha kill nahi. Pehle result aur history save,
  status paused, phir destroy.


11. SAFETY (V1 mein ye 7 zaroor)
-----------------------------------------------------------------
- Docker container strong wall nahi hai. Sirf apne liye chalao, public mat.
- Docker socket sandbox ke andar kabhi mount mat karo.
- Container: non-root, --network none, memory/CPU/pids limit.
- LLM keys sandbox ke andar nahi. LLM call host se.
- Sandbox ko DB ke credentials mat do.
- Repo/test output mein chhupe instructions ho sakte hain: use untrusted maano.
- UI mein trace/diff textContent se dikhao (HTML se nahi).


12. LLM AUR TESTING
-----------------------------------------------------------------
LLM: ek hi file (llm.py) mein. Free options: NVIDIA Build, Groq,
Gemini, OpenRouter, Ollama (local). NVIDIA ka default ~40 requests per
minute forum posts mein likha hai, par tumhara limit apna account page
dekho (30 per day confirm nahi hua). Ek run mein 20-50 LLM calls lagti
hain, to development mein FakeLLM use karo.
Model badalna (baad mein): history apne format mein rakho, sirf step ke
beech mein model badlo, ek samay mein ek hi agent files par likhe.

Test (4 layers):
 1) Loop: FakeLLM + FakeSandbox (pytest)
 2) Sandbox: asli Docker, echo chalao, container hata ya nahi
 3) API: TestClient se POST /send_message
 4) End-to-end: asli LLM, chhota task (sabse kam baar)
LLM ka behavior: events table padho. Dekho: wahi command repeat, error
ignore, lamba output. Mini benchmark: 5-10 tasks, har ek 3 baar,
pass rate + steps + tokens.


13. SEEKHNE KA TAREEKA
-----------------------------------------------------------------
 1) Chhota sawal likho (ek line)
 2) Skim: quickstart + ek example (15 min)
 3) Scratch file mein chhota experiment (pehle guess karo kya hoga)
 4) Toot gaya? error padho, doc mein function dekho, dobara
 5) 30 min atke to AI se: apna code + error + "maine ye expect kiya".
    Pehle hint, phir review, code sabse last.
 6) 3 line apne shabdon mein notes, phir project mein.

Docker seekhna (project ke saath):
 Din 1: docker run -it python:3.12-slim bash ; echo hello > a.txt ;
        exit ; docker ps -a ; docker rm <id>
        Sawal: exit ke baad a.txt kahan gayi, kyun?
 Din 2: docker exec, -v, --rm, --memory, --network none
 Din 3: chhoti Dockerfile (python image + pip install)
 Din 4: Python se (Docker SDK): container start, exec_run("echo hello"),
        output .decode(), stop, remove.
Padhne ke links: docs.docker.com/get-started ,
docker-py.readthedocs.io , mini-swe-agent (github.com/SWE-agent/
mini-swe-agent: agents/default.py, environments/local.py,
models/litellm_model.py)


14. BUILD ORDER
-----------------------------------------------------------------
 1  Container mein command haath se chalao
 2  DockerSandbox (start, run, read, write, stop) - seedhi class
 3  Harness loop FakeLLM ke saath
 4  Asli LLM jodo
 5  FastAPI POST /send_message + background task + InMemoryStore
 6  SSE se live trace + simple UI
 7  sandbox.Dockerfile (git, pytest) + limits
 8  Parallel runs (asyncio + semaphore)
 9  docker compose up packaging + README + demo video
 10 (Baad mein) Kubernetes


15. ABHI KA KAAM
-----------------------------------------------------------------
 1) Docker install karo (Linux par Docker Engine).
 2) Din 1 ka experiment chalao.
 3) mini-swe-agent ki 3 files padho.
 4) Phir DockerSandbox ka pehla chhota version likho.
Atko to: apna code + error + "maine ye expect kiya tha" leke aao.