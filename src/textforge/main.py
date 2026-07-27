"""textforge — mobile-first text transformation toolkit."""
import base64
import html
import re
import urllib.parse
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

app = FastAPI(title="textforge")

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


# ── Transform functions ──────────────────────────────────────────────

def to_upper(text: str) -> str:
    return text.upper()

def to_lower(text: str) -> str:
    return text.lower()

def to_title(text: str) -> str:
    return text.title()

def to_camel(text: str) -> str:
    """Convert to camelCase: 'hello world foo' -> 'helloWorldFoo'"""
    words = re.split(r'[\s_\-]+', text.strip())
    if not words or not words[0]:
        return ""
    result = words[0].lower()
    for w in words[1:]:
        if w:
            result += w[0].upper() + w[1:].lower()
    return result

def to_pascal(text: str) -> str:
    """Convert to PascalCase: 'hello world' -> 'HelloWorld'"""
    words = re.split(r'[\s_\-]+', text.strip())
    return "".join(w[0].upper() + w[1:].lower() for w in words if w)

def to_snake(text: str) -> str:
    """Convert to snake_case: 'Hello World' -> 'hello_world'"""
    # Handle camelCase: split on uppercase boundaries
    s1 = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', text.strip())
    s2 = re.sub(r'([a-z\d])([A-Z])', r'\1_\2', s1)
    s3 = re.sub(r'[\s\-]+', '_', s2)
    return s3.lower().strip('_')

def to_kebab(text: str) -> str:
    """Convert to kebab-case: 'Hello World' -> 'hello-world'"""
    s1 = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1-\2', text.strip())
    s2 = re.sub(r'([a-z\d])([A-Z])', r'\1-\2', s1)
    s3 = re.sub(r'[\s_]+', '-', s2)
    return s3.lower().strip('-')

def to_slug(text: str) -> str:
    """URL-friendly slug: 'Hello World!' -> 'hello-world'"""
    slug = text.strip().lower()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_]+', '-', slug)
    slug = re.sub(r'-{2,}', '-', slug)
    return slug.strip('-')

def sort_lines(text: str) -> str:
    lines = text.strip().splitlines()
    return "\n".join(sorted(lines))

def dedupe_lines(text: str) -> str:
    seen = set()
    result = []
    for line in text.strip().splitlines():
        if line not in seen:
            result.append(line)
            seen.add(line)
    return "\n".join(result)

def reverse_lines(text: str) -> str:
    lines = text.strip().splitlines()
    return "\n".join(reversed(lines))

def shuffle_lines(text: str) -> str:
    import random
    lines = text.strip().splitlines()
    random.shuffle(lines)
    return "\n".join(lines)

def count_text(text: str) -> str:
    chars = len(text)
    chars_no_spaces = len(text.replace(" ", "").replace("\n", "").replace("\t", ""))
    words = len(text.split())
    lines = len(text.splitlines()) if text.strip() else 0
    return f"Characters: {chars}\nCharacters (no spaces): {chars_no_spaces}\nWords: {words}\nLines: {lines}"

def b64_encode(text: str) -> str:
    return base64.b64encode(text.encode()).decode()

def b64_decode(text: str) -> str:
    try:
        return base64.b64decode(text.strip().encode()).decode()
    except Exception:
        return "[Invalid base64 input]"

def url_encode(text: str) -> str:
    return urllib.parse.quote(text, safe='')

def url_decode(text: str) -> str:
    return urllib.parse.unquote(text.strip())

def reverse_text(text: str) -> str:
    return text[::-1]

def strip_html(text: str) -> str:
    """Strip HTML tags and decode entities."""
    result = re.sub(r'<[^>]+>', '', text)
    return html.unescape(result)


TRANSFORMS = {
    "upper": ("UPPERCASE", to_upper, "HELLO WORLD"),
    "lower": ("lowercase", to_lower, "hello world"),
    "title": ("Title Case", to_title, "Hello World"),
    "camel": ("camelCase", to_camel, "helloWorld"),
    "pascal": ("PascalCase", to_pascal, "HelloWorld"),
    "snake": ("snake_case", to_snake, "hello_world"),
    "kebab": ("kebab-case", to_kebab, "hello-world"),
    "slug": ("URL Slug", to_slug, "hello-world"),
    "sort": ("Sort Lines", sort_lines, "apple\nbanana\ncherry"),
    "dedupe": ("Deduplicate Lines", dedupe_lines, "apple\nbanana"),
    "reverse": ("Reverse Lines", reverse_lines, "cherry\nbanana\napple"),
    "shuffle": ("Shuffle Lines", shuffle_lines, "banana\napple\ncherry"),
    "reversetext": ("Reverse Text", reverse_text, "dlroW olleH"),
    "count": ("Count", count_text, "Characters: 11\nWords: 2\nLines: 1"),
    "b64enc": ("Base64 Encode", b64_encode, "SGVsbG8gV29ybGQ="),
    "b64dec": ("Base64 Decode", b64_decode, "Hello World"),
    "urlenc": ("URL Encode", url_encode, "Hello%20World"),
    "urldec": ("URL Decode", url_decode, "Hello World"),
    "striphtml": ("Strip HTML", strip_html, "Hello World"),
}


# ── Routes ────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request, "index.html", {
            "transforms": TRANSFORMS,
            "result": "",
            "input_text": "",
        }
    )


@app.post("/transform", response_class=HTMLResponse)
async def transform(
    request: Request,
    text: str = Form(default=""),
    action: str = Form(default=""),
):
    result = ""
    if action in TRANSFORMS:
        try:
            result = TRANSFORMS[action][1](text)
        except Exception as e:
            result = f"[Error: {e}]"

    return templates.TemplateResponse(
        request, "index.html", {
            "transforms": TRANSFORMS,
            "result": result,
            "input_text": text,
            "active_action": action,
        }
    )
