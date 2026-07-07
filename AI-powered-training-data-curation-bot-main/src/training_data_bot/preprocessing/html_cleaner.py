from bs4 import BeautifulSoup
import re
import logging

logger = logging.getLogger("training_data_bot.html_cleaner")

def clean_html(html: str) -> str:
    """Extract meaningful text from HTML, removing scripts, styles, nav, etc."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove unwanted tags
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
        tag.decompose()

    # Extract visible text
    text = soup.get_text(separator=" ", strip=True)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text

def contains_html(text: str) -> bool:
    """Detect if input contains HTML markup."""
    return bool(re.search(r"<[a-z][\s\S]*?>", text, re.IGNORECASE))