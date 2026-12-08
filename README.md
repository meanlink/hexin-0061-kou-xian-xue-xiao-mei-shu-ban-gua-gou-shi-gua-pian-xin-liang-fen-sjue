# 扣线 · 学校美术板挂钩试挂偏心量分档

钟潭学校的四名美术助教用缩比挂架安排展板。画作先系在各自背板上，逐件试挂登记孔距和偏心。以往偏心分档没有统一口径，展示行里的底边缝也会错开，值周老师还要在纸上核对所有槽位。本后端把参考挂件、试挂读数和成排展示签审串联。

## 运行

```sh
cp .env.example .env
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
curl -fsS http://127.0.0.1:18490/health
curl -fsS http://127.0.0.1:18490/openapi.json
```

网关、FastAPI、PostgreSQL 本机端口 18490、19490、17990，由环境文件配置，另外可调数据库口令、JWT、seed 开关。Worker 后台分档，Redis 保存心跳。数据模型位于 backend/migrations，业务在 backend/domain。宿主启动配置 DATABASE_URL、REDIS_URL、PROJECT_ID、JWT_SECRET，运行 uvicorn main:app 和 python -m core.queue_worker。重复 seed 不改已经试挂或上墙的画作。许可见 LICENSE。

| 账号 | 密码 | 工作 |
|---|---|---|
| admin | admin-hexin-demo | 新建板、挂钩模式、样本、展示行，以完整性签发 |
| operator | operator-hexin-demo | 试挂、发分档、按行排入画作 |
| viewer | viewer-hexin-demo | 查三档、展墙和签发名 |

使用 POST /auth/login 获取 Bearer 凭证。角色见 core/access.py 和迁移 001，偏心分组见 domain/examples.py 和迁移 020，布局规则见 domain/placements.py 和迁移 030。

## 值周展陈剧本

1. 08:20 查询 GET /reference-hangs，核对九次已分档的标尺试挂及三档。
2. 08:30 使用 POST /hangs 提交 ref、board_code、hook_code、eccentricity_mm、bottom_gap_mm。BOARD-N1 用 49 mm 孔距，偏心量 0.15 mm、底缝 2.9 mm。
3. 08:40 以 POST /hangs/{ref}/assess 发后台分档，使用 GET /jobs/{id} 或 GET /hangs/{ref}/assess 查三个收缩质心。
4. 08:50 向 POST /rows/ROW-HALL2/slots 提交 trial_ref 和 ordinal。第一张板确定整行 flush 分组，第三张作品用 54 mm 孔距时落到 offset，即使底缝 3.1 mm 也不可补位。
5. 09:00 另一张同组试挂底缝 4 mm，超过 3±0.35 mm 容差；最终选同组且底缝 3.2 mm 的第二张。
6. 09:10 管理员 POST /rows/ROW-HALL2/publish，满两格可签发。GET /rows/ROW-HALL2 展示两格顺序和批准者。

## 判定方法

以孔距、背板弧度量和实际偏心量为三轴，先求每组均值、全样本均值和组内合并方差。取组内标准差的中位数作为稳定项，将标准化质心差做阈值 0.7 的软收缩。按收缩质心的标准化距离及组先验判类。底边间隙用试挂实测独立筛选，保持整行的同档与同容差规则。
