import os
import logging
from enum import Enum
from typing import Iterable

import requests
from requests import RequestException, Response

TARGET_SERVICE_URL = os.getenv("TARGET_SERVICE_URL", "https://httpstat.us")
STATUS_CODES_TO_CHECK = [102, 204, 303, 404, 500]
REQUEST_TIMEOUT_SECONDS = 10
USER_AGENT = "http-status-monitor/1.0"

class StatusClass(Enum):
    INFORMATIONAL = "1xx"
    SUCCESS = "2xx"
    REDIRECCTION = "3xx"
    CLIENT_ERROR = "4xx"
    SERVER_ERROR = "5xx"
    UNKNOWN = "unknown"

class HttpStatusCheckError(Exception):
    """Raised when the target service returns a 4xx or 5xx HTTP status code."""

def configure_logging() -> None:
    """Configures application logging format and level."""

    logging.basicConfig(
        level = logging.INFO,
        format = "%(asctime)s | %(levelname)s | %(message)s",
    )

def get_status_class(status_code : int) -> StatusClass:
    """Returns the HTTP status class for the given status code."""

    if 100 <= status_code <= 199:
        return StatusClass.INFORMATIONAL
    
    if 200 <= status_code <= 299:
        return StatusClass.SUCCESS
    
    if 300 <= status_code <= 399:
        return StatusClass.REDIRECCTION
    
    if 400 <= status_code <= 499:
        return StatusClass.CLIENT_ERROR
    
    if 500 <= status_code <= 599:
        return StatusClass.SERVER_ERROR
    
    return StatusClass.UNKNOWN

def is_loggable_status(status_class : StatusClass) -> bool:
    """Checks whether the response should be logged as a non-error result"""

    return status_class in {
        StatusClass.INFORMATIONAL,
        StatusClass.SUCCESS,
        StatusClass.REDIRECCTION
    }

def is_error_status(status_class : StatusClass) -> bool:
    """Checks whether the response should be treated as an error."""

    return status_class in {
        StatusClass.CLIENT_ERROR,
        StatusClass.SERVER_ERROR
    }

def build_status_url(status_code : int) -> str:
    """Builds the request URL for a specific HTTP status code."""

    return f"{TARGET_SERVICE_URL}/{status_code}"

def send_status_request(status_code : int) -> Response:
    """Sends an HTTP GET request for the given status code."""

    request_url = build_status_url(status_code)

    return requests.get(
        request_url,
        timeout=REQUEST_TIMEOUT_SECONDS,
        allow_redirects=False,
        headers={
            "User-Agent": USER_AGENT 
        },
    )

def process_response(response : Response) -> None:
    """Processes an HTTP response according to its status class."""

    status_code = response.status_code
    status_class = get_status_class(status_code)
    response_body = response.text.strip()

    if is_loggable_status(status_class):
        logging.info(
            "Received %s response | status_code=%s | body=%r",
            status_class.value,
            status_code,
            response_body
        )
        return
    
    if is_error_status(status_class):
        raise HttpStatusCheckError(
            f"HTTP status check failed | "
            f"status_class={status_class.value} | "
            f"status_code={status_code} | "
            f"body={response_body!r}"
        )
    
    logging.warning(
        "Received unexpected HTTP status | status_code=%s | body=%r",
        status_code,
        response_body,
    )

def run_status_check(status_code : int) -> None:
    """Runs a single HTTP status check."""

    request_url = build_status_url(status_code)
    logging.info("Sending request | url=%s", request_url)

    try:
        response = send_status_request(status_code)
        process_response(response)
        
    except RequestException as error:
        raise RuntimeError(
            f"Network error while requesting {request_url}: {error}"
        ) from error
    

def run_status_checks(status_codes : Iterable[int]) -> None:
    """Runs multiple HTTP status checks"""

    logging.info("Starting HTTP status monitor")
    logging.info("Target Service: %s", TARGET_SERVICE_URL)

    for status_code in status_codes:
        try:
            run_status_check(status_code)
        except Exception as error:
            logging.error("Status check failed | status_code=%s | error=%s", status_code, error)

    logging.info("HTTP Status monitor finished")

def main() -> None:
    """Application entry point"""

    configure_logging()
    run_status_checks(STATUS_CODES_TO_CHECK)

if __name__ == "__main__":
    main()



