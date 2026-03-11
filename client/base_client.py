import requests
import logging
from typing import Any, Dict, Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from config.settings import get_settings


class BaseClient:
    """基础HTTP客户端，支持连接池复用、重试和错误处理"""

    def __init__(self, base_url: Optional[str] = None, timeout: Optional[int] = None):
        settings = get_settings()
        self.base_url = base_url or settings.CPP_SERVICE_URL
        self.timeout = timeout or settings.CPP_SERVICE_TIMEOUT
        self.logger = logging.getLogger(self.__class__.__name__)
        self.session = requests.Session()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.ConnectionError, requests.Timeout))
    )
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        json: Optional[Dict] = None,
        **kwargs
    ) -> Any:
        """发送HTTP请求，支持自动重试"""
        try:
            url = f"{self.base_url}{endpoint}"
            self.logger.info(f"Requesting {method} {url}")

            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=json,
                timeout=self.timeout,
                **kwargs
            )
            response.raise_for_status()
            return response.json()

        except requests.HTTPError as e:
            response_preview = (e.response.text[:200] + "...") if e.response and len(e.response.text) > 200 else (e.response.text if e.response else "N/A")
            self.logger.error(f"HTTP error: {e}, response: {response_preview}")
            raise
        except requests.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            raise

    def get(self, endpoint: str, params: Optional[Dict] = None) -> Any:
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint: str, json: Optional[Dict] = None) -> Any:
        return self._request("POST", endpoint, json=json)
