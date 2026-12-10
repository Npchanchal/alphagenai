FROM node:22-alpine AS build
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
ARG VITE_API_BASE=
ARG VITE_PLAUSIBLE_DOMAIN=
ARG VITE_GA_MEASUREMENT_ID=
ARG VITE_GSC_VERIFICATION=
ARG VITE_BING_VERIFICATION=
ARG VITE_TWITTER_SITE=
ENV VITE_API_BASE=$VITE_API_BASE
ENV VITE_PLAUSIBLE_DOMAIN=$VITE_PLAUSIBLE_DOMAIN
ENV VITE_GA_MEASUREMENT_ID=$VITE_GA_MEASUREMENT_ID
ENV VITE_GSC_VERIFICATION=$VITE_GSC_VERIFICATION
ENV VITE_BING_VERIFICATION=$VITE_BING_VERIFICATION
ENV VITE_TWITTER_SITE=$VITE_TWITTER_SITE
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY nginx.static.conf /etc/nginx/snippets/static-cache.conf
COPY nginx.spa-routes.conf /etc/nginx/snippets/spa-routes.conf
COPY nginx.finops-host.conf /tmp/nginx.finops-host.conf
# Compose API is the `api` service; production Fargate uses loopback (see Dockerfile.aws).
RUN sed 's/127\.0\.0\.1:8000/api:8000/g' /tmp/nginx.finops-host.conf > /etc/nginx/snippets/finops-host.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
