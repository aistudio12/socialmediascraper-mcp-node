FROM public.ecr.aws/docker/library/node:22-bookworm-slim
LABEL org.opencontainers.image.title="SocialMediaScraper offline MCP preview"
LABEL org.opencontainers.image.description="Pinned MIT adapter, 197 dated operations; paid execution permanently disabled in this image"
LABEL org.opencontainers.image.source="https://github.com/aistudio12/socialmediascraper-mcp-node"
LABEL org.opencontainers.image.url="https://socialmediascraper.org/"
LABEL org.opencontainers.image.licenses="MIT"
WORKDIR /app
RUN node --input-type=module -e 'import{createHash}from"node:crypto";import{writeFileSync}from"node:fs";const r=await fetch("https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz");if(!r.ok)throw Error("Release download failed");const b=Buffer.from(await r.arrayBuffer());if(createHash("sha256").update(b).digest("hex")!=="98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e")throw Error("Release digest mismatch");writeFileSync("/tmp/adapter.tgz",b);'
RUN npm init -y >/dev/null && npm install --omit=dev --ignore-scripts --no-audit --no-fund /tmp/adapter.tgz && rm /tmp/adapter.tgz
COPY entrypoint.mjs /app/entrypoint.mjs
COPY LICENSE README.md /app/
USER node
ENTRYPOINT ["node", "/app/entrypoint.mjs"]
