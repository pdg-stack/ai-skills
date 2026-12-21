# Designed to Scale (system design)

- **Base URL:** https://designed-to-scale.vercel.app/
- **Author:** Dilum Sanjaya
- **Route pattern:** hash routes, `https://designed-to-scale.vercel.app/#/<slug>/<step>`. Step 1 is the first step; the step number in the URL jumps to that step (for example `#/load-balancing/2`). Link to `/1` unless a later step is the point.
- **Interactivity (verified):** an isometric diagram with live stat tiles (users, requests per second, latency, errors, healthy servers) that changes as you advance. Each lesson is 10 to 12 steps with Back/Next, Replay, Pause, a step timeline, a "key idea" box and "what changed" notes. Arrow keys step, Space pauses. Also has Practice, Blueprints and Cheatsheets tabs (not explored).
- **Quirks:** JavaScript only, so a plain fetch returns an empty shell. 20+ interface languages. 40 lessons are listed in the menu.

## Topic to URL

| Topic keywords | Lesson | URL |
|---|---|---|
| request, browser to server, lifecycle | How a Request Travels | https://designed-to-scale.vercel.app/#/request-lifecycle/1 |
| latency, throughput, p95 | Latency & Throughput | https://designed-to-scale.vercel.app/#/latency-throughput/1 |
| back-of-envelope, estimation, capacity | Napkin Math | https://designed-to-scale.vercel.app/#/napkin-math/1 |
| scale up, scale out, vertical, horizontal | Vertical vs Horizontal | https://designed-to-scale.vercel.app/#/vertical-horizontal/1 |
| load balancer, round robin, least connections, health check | Load Balancing | https://designed-to-scale.vercel.app/#/load-balancing/1 |
| stateless, sessions | Stateless Services | https://designed-to-scale.vercel.app/#/stateless/1 |
| cache, eviction, cache-aside, TTL | Caching | https://designed-to-scale.vercel.app/#/caching/1 |
| CDN, edge | Content Delivery | https://designed-to-scale.vercel.app/#/cdn/1 |
| SQL, NoSQL, relational, document store | SQL vs NoSQL | https://designed-to-scale.vercel.app/#/sql-nosql/1 |
| index, B-tree lookup | Indexes | https://designed-to-scale.vercel.app/#/indexes/1 |
| LSM, B-tree, storage engine | Storage Engines | https://designed-to-scale.vercel.app/#/storage-engines/1 |
| replica, leader, follower, replication lag | Replication | https://designed-to-scale.vercel.app/#/replication/1 |
| shard, partition, shard key | Sharding | https://designed-to-scale.vercel.app/#/sharding/1 |
| consistent hashing, hash ring | Consistent Hashing | https://designed-to-scale.vercel.app/#/consistent-hashing/1 |
| unique ID, snowflake, UUID | Unique IDs at Scale | https://designed-to-scale.vercel.app/#/unique-ids/1 |
| CAP, consistency, eventual | CAP & Consistency | https://designed-to-scale.vercel.app/#/cap/1 |
| consensus, Raft, Paxos, leader election, quorum | Consensus & Leaders | https://designed-to-scale.vercel.app/#/consensus/1 |
| transaction, ACID, isolation level | Transactions & Isolation | https://designed-to-scale.vercel.app/#/transactions/1 |
| file upload, blob, object storage, media | Files & Media | https://designed-to-scale.vercel.app/#/files/1 |
| REST, RPC, gRPC, GraphQL, API style | REST, RPC & GraphQL | https://designed-to-scale.vercel.app/#/apis/1 |
| message queue, worker, backpressure | Message Queues | https://designed-to-scale.vercel.app/#/queues/1 |
| pub/sub, event, fan-out, topic | Pub/Sub & Events | https://designed-to-scale.vercel.app/#/pubsub/1 |
| websocket, polling, server-sent events, real-time | Real-time Updates | https://designed-to-scale.vercel.app/#/realtime/1 |
| redundancy, failover, single point of failure | Redundancy & Failover | https://designed-to-scale.vercel.app/#/redundancy/1 |
| rate limit, token bucket, throttling | Rate Limiting | https://designed-to-scale.vercel.app/#/rate-limiting/1 |
| timeout, retry, backoff, circuit breaker | Timeouts & Retries | https://designed-to-scale.vercel.app/#/timeouts-retries/1 |
| logs, metrics, tracing, monitoring | Observability | https://designed-to-scale.vercel.app/#/observability/1 |
| monolith, microservices | Monolith vs Microservices | https://designed-to-scale.vercel.app/#/microservices/1 |
| service discovery, registry | Service Discovery | https://designed-to-scale.vercel.app/#/service-discovery/1 |
| saga, distributed transaction, compensation | Sagas & Distributed Tx | https://designed-to-scale.vercel.app/#/sagas/1 |
| batch, stream processing | Batch & Stream Processing | https://designed-to-scale.vercel.app/#/batch-stream/1 |
| authentication, login, tokens, JWT | Authentication | https://designed-to-scale.vercel.app/#/authentication/1 |
| authorization, roles, permissions | Authorization | https://designed-to-scale.vercel.app/#/authorization/1 |
| encryption, secrets, keys | Encryption & Secrets | https://designed-to-scale.vercel.app/#/encryption/1 |
| testing strategy | Testing | https://designed-to-scale.vercel.app/#/testing/1 |
| CI/CD, deploy, blue-green, canary | CI/CD & Deployments | https://designed-to-scale.vercel.app/#/cicd/1 |
| high-level vs low-level design | HLD & LLD | https://designed-to-scale.vercel.app/#/hld-lld/1 |
| URL shortener, TinyURL | Design a URL Shortener | https://designed-to-scale.vercel.app/#/design-url-shortener/1 |
| news feed, timeline | Design a News Feed | https://designed-to-scale.vercel.app/#/design-news-feed/1 |
| chat, messaging app | Design a Chat System | https://designed-to-scale.vercel.app/#/design-chat/1 |

## Course map (9 sections)

1. Foundations (3), 2. Scaling (5), 3. Data & Storage (11), 4. Communication (4), 5. Reliability (4), 6. Architecture (4), 7. Security (3), 8. Shipping (2), 9. Whole Systems (4).
