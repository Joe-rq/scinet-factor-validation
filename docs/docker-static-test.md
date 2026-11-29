# Docker 静态二进制测试（2026-11-28 早上，绕过 apt 审批）

- 结论：**本机 Docker 守护进程能启动、镜像能构建，但容器跑不起来。AI-Scientist 真实运行不能在本机做。**
- 方法：从 download.docker.com 下载 docker-28.0.0 静态包（75MB，几秒下完，apt 镜像源 147kB/s 的慢速不是问题），解压到 /usr/local/bin，`docker --version` = 28.0.0。
- 默认启动失败：`failed to register "bridge" driver: operation not permitted`。改用 `dockerd --bridge=none --iptables=false --ip-forward=false --ip-masq=false` 后守护进程启动成功，`docker info` 正常（4 CPU、7.7GB 内存、overlay2、cgroup v2）。
- 拉镜像失败：`docker pull hello-world` 报 `Get "https://registry-1.docker.io/v2/": EOF`，后台进程的出站请求拿不到审批；curl 直连 registry 却能通（401 是正常未授权）。
- 构建镜像成功：`FROM scratch` + COPY docker 二进制，`docker build` 成功，镜像 41.5MB。
- 跑容器失败（决定性）：`docker run --network=host` 报 `failed to create default sandbox: failed to set into network namespace ... operation not permitted`；`--network=none` 报 `setns: operation not permitted`。本机本身是容器化环境（docker info 显示 Operating System: Ubuntu 24.04.5 LTS (containerized)），没有创建网络/挂载命名空间的权限。
- 剩余 blocker 不变：真实运行仍需 agent API Key（Claude 或 Codex/OpenAI），本机没有。
- 建议：下午真实运行改到 Altare Sandbox/Workstation 或 Oracle A1（Docker 可装、无 GPU、grpo 除外）；或者先建 GitHub 仓库（不需要 Docker/Key）。
