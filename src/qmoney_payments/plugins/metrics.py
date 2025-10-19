import time
from typing import Dict, Any
from dataclasses import dataclass, field
from collections import defaultdict
from .base import QMoneyPlugin


@dataclass
class RequestMetrics:
    """Metrics for API requests"""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_duration: float = 0.0
    requests_by_endpoint: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    errors_by_type: Dict[str, int] = field(default_factory=lambda: defaultdict(int))


class MetricsPlugin(QMoneyPlugin):
    """Plugin for collecting request metrics"""
    
    def __init__(self):
        self.metrics = RequestMetrics()
        self._request_start_times = {}
    
    def before_request(self, method: str, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Record request start time"""
        request_id = id(data)
        self._request_start_times[request_id] = time.time()
        self.metrics.total_requests += 1
        self.metrics.requests_by_endpoint[endpoint] += 1
        
        return data
    
    def after_response(self, method: str, endpoint: str, response: Dict[str, Any]) -> Dict[str, Any]:
        """Record successful request"""
        request_id = id(response)
        self._record_success(request_id)
        self.metrics.successful_requests += 1
        
        return response
    
    def on_error(self, method: str, endpoint: str, error: Exception) -> None:
        """Record failed request"""
        error_type = type(error).__name__
        self.metrics.failed_requests += 1
        self.metrics.errors_by_type[error_type] += 1
    
    def _record_success(self, request_id: int) -> None:
        """Record successful request duration"""
        if request_id in self._request_start_times:
            duration = time.time() - self._request_start_times.pop(request_id)
            self.metrics.total_duration += duration
    
    def get_metrics(self) -> RequestMetrics:
        """Get current metrics"""
        return self.metrics
    
    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary"""
        avg_duration = (
            self.metrics.total_duration / self.metrics.successful_requests
            if self.metrics.successful_requests > 0 else 0
        )
        
        error_rate = (
            self.metrics.failed_requests / self.metrics.total_requests
            if self.metrics.total_requests > 0 else 0
        )
        
        return {
            'total_requests': self.metrics.total_requests,
            'successful_requests': self.metrics.successful_requests,
            'failed_requests': self.metrics.failed_requests,
            'error_rate': error_rate,
            'average_duration': avg_duration,
            'requests_by_endpoint': dict(self.metrics.requests_by_endpoint),
            'errors_by_type': dict(self.metrics.errors_by_type),
        }
    
    def reset_metrics(self) -> None:
        """Reset all metrics"""
        self.metrics = RequestMetrics()
        self._request_start_times.clear()