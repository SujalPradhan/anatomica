FROM node:22-slim AS build
WORKDIR /src/app
COPY app/package.json app/package-lock.json ./
RUN npm ci
COPY app/ ./
RUN npm run build

FROM node:22-slim AS voice
WORKDIR /srv/server
COPY server/package.json server/package-lock.json ./
RUN npm ci --omit=dev --onnxruntime-node-install-cuda=skip
RUN node -e "const {KokoroTTS}=await import('kokoro-js');await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX',{dtype:'fp32',device:'cpu'})" --input-type=module

FROM node:22-slim
ENV NODE_ENV=production
ENV PORT=8080
WORKDIR /srv
COPY --from=voice /srv/server/node_modules ./server/node_modules
COPY server/*.mjs server/package.json ./server/
COPY --from=build /src/app/dist ./app/dist
USER node
EXPOSE 8080
CMD ["node", "server/index.mjs"]
