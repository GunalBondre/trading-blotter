FROM node:24-alpine

WORKDIR /srv/web
COPY package.json package-lock.json ./
RUN npm ci --no-fund --no-audit

COPY . .
CMD ["npm", "run", "dev"]
