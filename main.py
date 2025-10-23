from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx
from bs4 import BeautifulSoup

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/outline")
async def get_outline(country: str = Query(...)):
    url = f"https://en.wikipedia.org/wiki/{country.replace(' ', '_')}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
    if response.status_code != 200:
        return {"error": f"Could not fetch Wikipedia page for {country}"}

    soup = BeautifulSoup(response.text, "lxml")
    headings = soup.find_all([f'h{i}' for i in range(1, 7)])

    markdown_outline = "## Contents\n\n"
    markdown_outline += f"# {country}\n\n"
    for tag in headings:
        level = int(tag.name[1])
        markdown_outline += f"{'#' * level} {tag.get_text(strip=True)}\n\n"

    return {"country": country, "outline": markdown_outline}
