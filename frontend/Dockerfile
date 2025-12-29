FROM node:20-alpine AS builder
WORKDIR /src
COPY src/ ./

FROM nginx:1.25-alpine
COPY --from=builder /src /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
