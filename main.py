import os
from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from openai import OpenAI

app = FastAPI()

templates = Jinja2Templates(directory="templates")

api_key = os.getenv("OPENAI_API_KEY")
openai_client = OpenAI(api_key=api_key)

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/generate-metadata")
async def generate_metadata(
    topic: str = Form(...),
    thumbnail: UploadFile = File(None)
):
    try:
        prompt = f"""
        Mera YouTube Video Topic hai: '{topic}'.
        Is video ke liye:
        1. 3 High CTR Titles (Hindi/English Mix Hinglish Style)
        2. Complete SEO Description with Hashtags
        3. Top 15 Search Tags
        """

        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional YouTube SEO Expert."},
                {"role": "user", "content": prompt}
            ]
        )

        return {
            "status": "success",
            "topic": topic,
            "ai_suggestion": response.choices[0].message.content
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e)}
        )

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)