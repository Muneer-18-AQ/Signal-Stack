
import requests
import time
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
import trafilatura

USER_AGENT = "SignalStackBot/1.0 (Company Research; educational project)"
MAX_PAGES = 5

IMPORTANT_KEYWORDS = [
    "about", "service", "product", "solution",
    "program", "course", "partner", "business", "company"
]


def check_robots(url):
    """Check robots.txt and return permission plus diagnostic."""

    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    try:
        response = requests.get(
            robots_url,
            headers={"User-Agent": USER_AGENT},
            timeout=10
        )

        if response.status_code == 404:
            return True, "robots.txt not found; access permitted."

        if response.status_code != 200:
            return False, f"robots.txt returned HTTP {response.status_code}"

        parser = RobotFileParser()
        parser.parse(response.text.splitlines())

        allowed = parser.can_fetch(USER_AGENT, url)

        if not allowed:
            return False, "robots.txt does not permit crawling this page."

        return True, "Access permitted."

    except requests.RequestException as error:
        return False, f"Could not check robots.txt: {error}"


def can_fetch(url):
    allowed, _ = check_robots(url)
    return allowed


def normalize_url(url):
    parsed = urlparse(url)
    path = parsed.path.rstrip("/") if parsed.path != "/" else "/"

    return parsed._replace(
        path=path,
        query="",
        fragment=""
    ).geturl()


def get_priority(url, link_text=""):
    text = (url + " " + link_text).lower()
    return sum(1 for keyword in IMPORTANT_KEYWORDS if keyword in text)


def get_internal_links(soup, current_url, allowed_domain):
    links = {}

    for tag in soup.find_all("a", href=True):
        full_url = urljoin(current_url, tag["href"])
        parsed = urlparse(full_url)

        if parsed.scheme not in ("http", "https"):
            continue

        if parsed.netloc.lower() != allowed_domain:
            continue

        clean_url = normalize_url(full_url)
        path = parsed.path.lower()

        if path.endswith((
            ".pdf", ".jpg", ".jpeg", ".png",
            ".gif", ".webp", ".zip", ".docx"
        )):
            continue

        link_text = tag.get_text(" ", strip=True)
        links[clean_url] = get_priority(clean_url, link_text)

    return links


def research_company(website):
    """Research up to five permitted pages from a company website."""

    result = {
        "title": "",
        "description": "",
        "content": "",
        "source_pages": [],
        "errors": [],
        "warnings": []
    }

    website = website.strip()

    if not website.startswith(("http://", "https://")):
        website = "https://" + website

    website = normalize_url(website)
    allowed_domain = urlparse(website).netloc.lower()

    if not allowed_domain:
        result["errors"].append("Invalid website URL.")
        return result

    pending_urls = {website: 100}
    visited_urls = set()
    all_content = []

    while pending_urls and len(result["source_pages"]) < MAX_PAGES:

        current_url = max(pending_urls, key=pending_urls.get)
        del pending_urls[current_url]

        if current_url in visited_urls:
            continue

        visited_urls.add(current_url)

        allowed, reason = check_robots(current_url)

        if not allowed:
            result["warnings"].append(
                f"Skipped {current_url}: {reason}"
            )
            continue

        try:
            response = requests.get(
                current_url,
                headers={"User-Agent": USER_AGENT},
                timeout=20,
                allow_redirects=True
            )

            if response.status_code != 200:
                result["warnings"].append(
                    f"HTTP {response.status_code} for {current_url}"
                )
                continue

            if urlparse(response.url).netloc.lower() != allowed_domain:
                result["warnings"].append(
                    f"Skipped external redirect: {response.url}"
                )
                continue

            content_type = response.headers.get("Content-Type", "").lower()

            if "text/html" not in content_type:
                result["warnings"].append(
                    f"Skipped non-HTML page: {current_url}"
                )
                continue

            final_url = normalize_url(response.url)

            if any(
                normalize_url(page["url"]) == final_url
                for page in result["source_pages"]
            ):
                continue

            soup = BeautifulSoup(response.text, "html.parser")

            title = (
                soup.title.get_text(strip=True)
                if soup.title else current_url
            )

            description_tag = soup.find(
                "meta",
                attrs={"name": "description"}
            )

            description = (
                description_tag.get("content", "")
                if description_tag else ""
            )

            extracted_text = trafilatura.extract(response.text) or ""

            if not extracted_text.strip():
                result["warnings"].append(
                    f"No readable text extracted from {current_url}"
                )

            if not result["source_pages"]:
                result["title"] = title
                result["description"] = description

            result["source_pages"].append({
                "title": title,
                "url": response.url,
                "content": extracted_text
            })

            all_content.append(f"{title}\n{extracted_text}")

            internal_links = get_internal_links(
                soup,
                response.url,
                allowed_domain
            )

            for link, priority in internal_links.items():
                if link not in visited_urls and link not in pending_urls:
                    pending_urls[link] = priority

            time.sleep(1)

        except requests.RequestException as error:
            result["warnings"].append(
                f"Request failed for {current_url}: {error}"
            )

        except Exception as error:
            result["warnings"].append(
                f"Error processing {current_url}: {error}"
            )

    result["content"] = "\n\n".join(all_content)

    if not result["source_pages"]:
        details = "\n".join(result["warnings"][:5])

        result["errors"].append(
            "No website pages could be researched successfully."
            + (f" Details:\n{details}" if details else "")
        )

    return result
