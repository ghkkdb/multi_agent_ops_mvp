\
from __future__ import annotations

from app.db import init_db
from app.services.knowledge_base import create_document


def main() -> None:
    init_db()

    docs = [
        {
            "title": "沉默用户运营 SOP",
            "content": """
沉默用户定义：连续 14 天未访问或未产生关键行为的用户。
处理策略：
1. 按注册时间、历史消费、兴趣偏好、最后活跃场景分层。
2. 新用户沉默优先使用产品价值教育和低门槛任务。
3. 高价值用户沉默优先使用专属权益和人工关怀。
4. 已流失用户不建议高频触达，需控制触达频率。
5. 所有营销触达必须保留退订入口并遵守平台规则。
""",
            "tags": ["用户运营", "沉默用户", "SOP"],
        },
        {
            "title": "营销内容风控规则",
            "content": """
营销内容不得包含绝对化承诺、虚假折扣、无法证明的收益承诺。
涉及价格、优惠券、退款、合同、发票、财务等内容必须进入人工审批。
短信、邮件、企微群发属于中风险动作，必须确认触达对象、频率和退订方式。
""",
            "tags": ["风控", "营销", "合规"],
        },
        {
            "title": "活动复盘指标规范",
            "content": """
活动复盘至少包含：曝光人数、触达人群、点击率、转化率、留存率、GMV、ROI、退款率、投诉率。
复盘需要区分自然增长和活动带来的增量，推荐设置对照组。
""",
            "tags": ["活动运营", "复盘", "指标"],
        },
        {
            "title": "客服 FAQ 示例",
            "content": """
用户询问优惠券不可用时，应先确认优惠券有效期、适用商品、最低消费门槛和账号状态。
如果涉及订单退款、赔偿或争议，应转人工处理。
""",
            "tags": ["客服", "FAQ"],
        },
    ]

    for doc in docs:
        create_document("demo", doc["title"], doc["content"], doc["tags"])

    print("Seed data inserted.")


if __name__ == "__main__":
    main()
