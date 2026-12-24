import copy

from core.settings import settings


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/142.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,image/apng,*/*;q=0.8,"
        "application/signed-exchange;v=b3;q=0.7"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Sec-Ch-Ua": '"Google Chrome";v="142", "Not-A.Brand";v="99"',
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": '"macOS"',
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
}

HEADERS.update({"Authorization": f"Discogs token={settings.discogs_token}"})

CDN_HEADERS = copy.deepcopy(HEADERS)
API_HEADERS = copy.deepcopy(HEADERS)

RETRYABLE_5XX = {500, 502, 503, 504}
RATE_LIMITED = 429

BACKOFF_5XX = [1, 2, 4]
BACKOFF_429 = [60, 300, 900] 

TIMEOUT = 30
N_CONCURRENT = 7
PER_PAGE = 30
DEFAULT_PAGE = 1
CHUNK_SIZE = 2 * 1024
