\
import asyncio
from app.db import init_db
from app.orchestrator import orchestrator

async def main():
    init_db()
    result = await orchestrator.create_and_run_task(
        tenant_id="demo",
        channel="test",
        objective="分析沉默用户并制定会员促活方案"
    )
    print(result["id"], result["status"], result["risk_level"])

if __name__ == "__main__":
    asyncio.run(main())
