# Stage 1: Build React SPA
FROM node:22-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json .npmrc ./
RUN npm ci

ARG REACT_APP_BACKEND_URL=""
ARG REACT_APP_WS_URL=""
ARG REACT_APP_GOOGLE_CLIENT_ID=""

ENV REACT_APP_BACKEND_URL=$REACT_APP_BACKEND_URL
ENV REACT_APP_WS_URL=$REACT_APP_WS_URL
ENV REACT_APP_GOOGLE_CLIENT_ID=$REACT_APP_GOOGLE_CLIENT_ID

COPY . .
RUN npm run build

# Stage 2: Serve static SPA with Nginx
FROM nginx:alpine

ENV PORT=80

COPY --from=builder /app/build /usr/share/nginx/html
COPY nginx.conf.template /etc/nginx/templates/default.conf.template

EXPOSE 80
