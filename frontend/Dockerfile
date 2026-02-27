FROM node:20-alpine

WORKDIR /usr/src/app

COPY package.json package.json
COPY vite.config.js vite.config.js
COPY index.html index.html
COPY src src

RUN npm install

ENV VITE_API_BASE_URL=http://backend:8000

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

