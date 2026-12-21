FROM node:22-alpine
WORKDIR /app
COPY server.mjs mock-rules.mjs ./
USER node
CMD ["node", "server.mjs"]
