
import requests
import trafilatura
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

HEADERS = {
    "User-Agent": "SignalStackBot/1.0 (Educational research project)"
}


def check_source(url):
    try:
        parsed = urlparse(url)

        robots_url = (
            f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        )

        robot = RobotFileParser()
        robot.set_url(robots_url)

        try:
            response = requests.get(
                robots_url,
                headers=HEADERS,
                timeout=10
            )

            if response.status_code == 200:
                robot.parse(response.text.splitlines())

            elif response.status_code in (404, 410):
                # No robots.txt file is published.
                robot.parse([])

            else:
                return {
                    "success": False,
                    "error": f"Could not verify robots.txt (HTTP {response.status_code})"
                }

        except requests.RequestException:
            return {
                "success": False,
                "error": "Could not check robots.txt"
            }

        if not robot.can_fetch(HEADERS["User-Agent"], url):
            return {
                "success": False,
                "error": "Crawling disallowed by robots.txt"
            }

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15
        )
        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type", ""
        )

        if "text/html" not in content_type:
            return {
                "success": False,
                "error": "URL does not return an HTML page"
            }

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        title = (
            soup.title.get_text(strip=True)
            if soup.title else url
        )

        text = trafilatura.extract(response.text) or ""

        if not text.strip():
            return {
                "success": False,
                "error": "No readable page content found"
            }

        return {
            "success": True,
            "title": title,
            "url": response.url,
            "content": text,
            "snippet": text[:500]
        }

    except requests.RequestException as error:
        return {
            "success": False,
            "error": str(error)
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
