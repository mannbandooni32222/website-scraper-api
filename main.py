from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup
import re

app = FastAPI()

# CORS (important for WordPress)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def scrape_site(url):
    if not url.startswith("http"):
        url = "https://" + url

    headers = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=headers, timeout=15)
    html = res.text
    soup = BeautifulSoup(html, "html.parser")

    # Email
    emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", html)
    email = emails[0] if emails else "Not found"

    # Phone
    phones = re.findall(r"\+?\d[\d\s\-]{8,}\d", html)
    phone = phones[0] if phones else "Not found"

    # Social links
    def social(domain):
        tag = soup.find("a", href=re.compile(domain))
        return tag["href"] if tag else "Not found"

    return {
        "Website": url,
        "Email": email,
        "Phone": phone,
        "Instagram": social("instagram.com"),
        "Facebook": social("facebook.com"),
        "Twitter": social("twitter.com|x.com"),
        "LinkedIn": social("linkedin.com"),
    }

@app.post("/scrape")
async def scrape(request: Request):
    data = await request.json()
    urls = data.get("urls", [])

    results = []
    for url in urls:
        try:
            results.append(scrape_site(url))
        except:
            results.append({"Website": url, "Error": "Failed"})

    return {"results": results}
