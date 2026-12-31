
**Concept:** Environment-based configuration

**Problem:** Hardcoded configuration makes applications difficult to deploy across different environments.

**Solution:** Use environment variables with sensible defaults for non-sensitive settings.

**Business benefit:** The same application code can run in development, testing and production without environment-specific code changes.

**System design principle:** Separation of configuration from application logic, also part of the [Twelve-Factor App methodology](https://12factor.net/config?utm_source=chatgpt.com).

[Twelve-Factor App methodology](https://12factor.net/config?utm_source=chatgpt.com).

## Environment-Based Configuration — Aasan Samajh

**Ek line mein:** App ke andar URLs, ports, ya keys likhne ke bajay unhe **bahar (environment variables)** se inject karo, taaki **wahi ek code** dev, testing, aur production mein bina badle chal sake.

### 1. Problem (Kya dikkat aati hai?)

Agar code mein direct values likh di jaayein (hardcoded):

Python

```python
DB_URL = "postgres://localhost:5432/mydb"
API_KEY = "sk-live-12345"
```

- **Deployment break:** Production pe deploy karne ke liye code edit karna padega.
    
- **Security risk:** API keys/passwords Git repo mein leak ho sakte hain.
    
- **Bugs:** Galti se staging ka config prod mein chala jaata hai.
    

### 2. Solution (Kaise karte hain?)

Values ko OS/container **environment variables** se padho, aur **non-sensitive** cheezon ke liye safe default rakho:

Python

```python
import os

PORT = int(os.getenv("PORT", "8000"))          # non-sensitive + default
DEBUG = os.getenv("DEBUG", "false") == "true" # non-sensitive + default
DB_URL = os.environ["DATABASE_URL"]           # sensitive/required -> no default
```

- **Rule:** Passwords/API keys ke liye hardcoded fallback mat do; secrets ke liye vault/secret manager use karo.
    

### 3. Business Benefit (Company ko kya faayda?)

- **Same artifact everywhere:** Ek hi build/Docker image dev → QA → prod mein promote hoti hai (re-building ya code change ki zaroorat nahi).
    
- **Faster, safer releases:** Config change bina code deploy ke ho sakta hai, rollback aasaan hota hai.
    

### 4. System Design Principle (Twelve-Factor App)

- **Separation of config from code:** Code aur config alag rahte hain.
    
- **Twelve-Factor App (Factor III — Config):** Har deploy (dev, staging, prod) ke liye config environment mein hoti hai; code repo mein sirf structure/defaults hote hain, secrets nahi.
    
badme srr dard kaam krta samjha