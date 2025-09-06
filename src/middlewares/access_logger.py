from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.background import BackgroundTask
from typing import Dict, Any, Optional
import uuid
import logging
import json
import time
from ..settings import settings

def setup_logger():
    logger = logging.getLogger("access_logger")
    logger.setLevel(logging.INFO)
    
    file_handler = logging.FileHandler(settings.access_log_path)
    
    class JsonFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:
            log_data = {
                "timestamp": self.formatTime(record),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "request_id": getattr(record, 'request_id', None),
                "req": getattr(record, 'req_data', None),
                "res": getattr(record, 'res_data', None),
                "process_time": getattr(record, 'process_time', None)
            }
            return json.dumps(log_data, ensure_ascii=False)
    
    file_handler.setFormatter(JsonFormatter())
    logger.addHandler(file_handler)
    return logger

logger = setup_logger()

class AccessLoggerHTTPMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        start_time = time.time()
        
        req_body = await self.get_request_body(request)
        req_data = {
            "method": request.method,
            "url": str(request.url),
            "body": req_body,
            "client": f"{request.client.host}:{request.client.port}" if request.client else None
        }
        
        response: Response = await call_next(request) 
        
        res_body = {}
        if response.status_code != 200:
            res_body = await self.get_response_body(response)
            
        process_time = time.time() - start_time
        res_data = {
            "status_code": response.status_code,
            "body": res_body,
            "process_time_seconds": round(process_time, 4)
        }
        
        task = BackgroundTask(
            self.write_log,
            request_id=request_id,
            req_data=req_data,
            res_data=res_data,
            process_time=process_time
        )
        response.background = task
        return response
    
    async def get_request_body(self, request: Request) -> Optional[Dict[Any, Any]]:
        try:
            return await request.json()
        except:
            return None
    
    async def get_response_body(self, response: Response) -> Any:
        try:
            body = b"".join([chunk async for chunk in response.body_iterator])
            async def async_iter():
                yield body
            response.body_iterator = async_iter()
            return json.loads(body.decode()) if body else None
        except:
            return None
    
    async def write_log(self, request_id: str, req_data: Dict, res_data: Dict, process_time: float):
        logger.info(
            "Request-Response log",
            extra={
                'request_id': request_id,
                'req_data': req_data,
                'res_data': res_data,
                'process_time': process_time
            }
        )