from http import HTTPStatus
import backoff
import os
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
# ==============================================




# ==============================================
# 
# ==============================================
class RateLimitException(Exception):
    pass
 
class CLOVAStudioExecutor:
    def __init__(self, host):
        self._host = host
        self._api_key = os.environ.get("NCP_CLOVASTUDIO_API_KEY")
        self._session = requests.Session()
        
        self._session.headers.update({
        'Content-Type': 'application/json; charset=utf-8',
        'Authorization': self._api_key
        })
        
        retry = Retry(connect=5, read=5, backoff_factor=0.5)
        adapter = HTTPAdapter(max_retries=retry)
        self._session.mount('https://', adapter)
 
    def _send_request(self, completion_request, endpoint):
        url = f"https://{self._host}{endpoint}"
        
        try:
            with self._session.post(url, json=completion_request, timeout=10) as response:
                _ = response.content  
                try:
                    res_json = response.json()
                except ValueError:
                    res_json = {"error_text": response.text}
                return res_json, response.status_code
            
        except Exception as e:
            raise Exception(f"요청 실패: {e}")
   
    @backoff.on_exception(backoff.expo, RateLimitException, max_tries=5, max_time=120, base=10)
    def execute(self, completion_request, endpoint):
        res, status = self._send_request(completion_request, endpoint) 
        if status == HTTPStatus.OK:
            return res, status
        elif status == HTTPStatus.TOO_MANY_REQUESTS:
            raise RateLimitException
        else:
            raise Exception(f"API Error: {res}, {status}")
        

class SegmentationExecutor(CLOVAStudioExecutor):
    def __init__(self, host):
        super().__init__(host)
        self.app_id = os.environ.get("NCP_CLOVASTUDIO_API_KEY")
         
    def execute(self, completion_request):
        endpoint = '/testapp/v1/api-tools/segmentation'
        res, status = super().execute(completion_request, endpoint)
        if status == HTTPStatus.OK and "result" in res:
            return res["result"]["topicSeg"]
        else:
            error_message = res.get("status", {}).get("message", "Unknown error") if isinstance(res, dict) else "Unknown error"
            raise ValueError(f"오류 발생: HTTP {status}, 메시지: {error_message}")
        
class EmbeddingTokenizerExecutor(CLOVAStudioExecutor):
    def __init__(self, host):
        super().__init__(host)
        self._host = host
        self._api_key = os.environ.get("NCP_CLOVASTUDIO_API_KEY")

    def execute(self, completion_request):
        endpoint = '/testapp/v1/api-tools/embedding/v2'
        res, status = super().execute(completion_request, endpoint)
        if status == HTTPStatus.OK and "result" in res:
            return res["result"]["embedding"]
        else:
            error_message = res.get("status", {}).get("message", "Unknown error") if isinstance(res, dict) else "Unknown error"
            raise ValueError(f"오류 발생: HTTP {status}, 메시지: {error_message}")
    
    def embed_query(self,text: str):
        request_data = {"text": text}
        response_data = self.execute(request_data)
        return response_data