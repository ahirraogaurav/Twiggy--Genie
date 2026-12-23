from fastapi import FastAPI
#object Created
app =FastAPI(title="Twiggy Genie")
#decorator which handel the /GET requests to/health
@app.get("/health")
#function when someone access this endpoint
def health():
    return{"status":"ok"}