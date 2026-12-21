FROM node:22-bookworm-slim
WORKDIR /app
COPY package*.json ./
RUN npm install --no-audit --no-fund
COPY . .
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3430
RUN npm run build
EXPOSE 3430
CMD ["node", "server.mjs"]
