# ModelScope limits (read from official docs: https://www.modelscope.ai/docs/studios/docker, .../intro, .../resource-selections)

Hard facts gathered from official docs pages (no speculation):

1. **Port 7860 is the only public ingress.** "When deploying to Docker Studio, we need to
   expose the service on `0.0.0.0` and specify the default service port as 7860.
   Port modification is currently not supported."
2. **Inside the container, any number of ports may be bound.** "Inside the container,
   you can open any number of ports." → loopback internal ports are fine.
3. **Multiple ports → external exposure workaround**: "If you want to expose services
   running on multiple ports to the external network, a workaround is to use a reverse
   proxy like Nginx to distribute requests from the public network (single port) to
   different internal ports."
4. **Runtime env vars are injected** into the running container. "Runtime:
   Variables will be injected into the environment when the container is running."
5. **Persistent storage**: "Data will be lost each time a Docker Studio restarts.
   If persistent storage is needed, we can use the `/mnt/workspace` directory to
   store data."
6. **Docker Studio real-name verification is required** to create.
7. **Files >100MB need Git LFS.** (from platform reference skill)
8. **Free tier ~20 studios across 4 accounts.** (from platform reference skill)

Usage rules honored in this repo:
- health-server.js binds only 127.0.0.1:7860 (single exposed port).
- Services 9120 (Hermes) and 8080 (Code Server) bind to loopback only.
- All secrets are injected via Studio runtime env or Studio Secrets; none committed.
- Data persisted under /mnt/workspace.
