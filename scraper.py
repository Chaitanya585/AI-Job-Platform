import requests
from bs4 import BeautifulSoup


def scrape_internshala(keyword="python"):

    url = f"https://internshala.com/jobs/{keyword}-jobs/"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }

    response = requests.get(url, headers=headers)

    print("STATUS:", response.status_code)

    soup = BeautifulSoup(response.text, "html.parser")

    jobs = []

    job_cards = soup.select(".individual_internship")

    print("FOUND JOB CARDS:", len(job_cards))

    for job in job_cards[:10]:

        try:
            title = job.select_one(".job-title-href").text.strip()
            company = job.select_one(".link_display_like_text").text.strip()
            link = "https://internshala.com" + job.select_one(".job-title-href")["href"]

            jobs.append({
                "title": title,
                "company": company,
                "platform": "Internshala",
                "link": link
            })

        except:
            continue
    return jobs