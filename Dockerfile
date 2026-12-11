# Container image for the Astropods deployment (see astropods.yml).
FROM node:22-slim

WORKDIR /app

# Install production dependencies first so this layer is cached.
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force

# App source (data/db.json is re-seeded automatically on first start).
COPY . .

# Run as the non-root user that ships with the node image.
RUN chown -R node:node /app
USER node

ENV PORT=3000
EXPOSE 3000

CMD ["node", "server.js"]
