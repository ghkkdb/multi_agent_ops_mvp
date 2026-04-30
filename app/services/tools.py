\
from __future__ import annotations

from typing import Dict, List


class ToolRegistry:
    """生产环境中这里应接入数据库、CRM、工单、短信、邮件、企微、BI 等系统。"""

    def query_operational_metrics(self, tenant_id: str, period_days: int = 30) -> Dict:
        # 示例数据。生产环境改为查询 ClickHouse / PostgreSQL / BI API。
        return {
            "tenant_id": tenant_id,
            "period_days": period_days,
            "dau": 18520,
            "wau": 73400,
            "mau": 226800,
            "new_users": 15320,
            "retention_d1": 0.382,
            "retention_d7": 0.186,
            "retention_d30": 0.074,
            "silent_users": 48200,
            "silent_user_ratio": 0.212,
            "paid_conversion": 0.046,
            "gmv": 1286500.0,
            "refund_rate": 0.018,
        }

    def query_user_segments(self, tenant_id: str) -> List[Dict]:
        return [
            {"segment": "new_users", "name": "新用户", "count": 15320, "priority": "high"},
            {"segment": "active_users", "name": "活跃用户", "count": 61200, "priority": "medium"},
            {"segment": "silent_users", "name": "沉默用户", "count": 48200, "priority": "high"},
            {"segment": "high_value_users", "name": "高价值用户", "count": 7200, "priority": "high"},
            {"segment": "lost_users", "name": "已流失用户", "count": 31800, "priority": "medium"},
        ]

    def send_preview_message(self, channel: str, content: str) -> Dict:
        # MVP 不真实发送，只生成预览记录。
        return {
            "channel": channel,
            "status": "preview_only",
            "content_preview": content[:200],
            "message": "MVP 模式未执行真实触达。",
        }


tool_registry = ToolRegistry()
