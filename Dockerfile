FROM node:20-alpine
WORKDIR /site
COPY site/package.json site/package-lock.json /site/
RUN npm ci
COPY site/_config.yml /site/
COPY site/source/_data /site/source/_data
COPY site/source/_posts /site/source/_posts
COPY site/themes /site/themes
ENV NODE_OPTIONS=--max-old-space-size=4096
EXPOSE 4000
CMD ["sh", "-c", "npx hexo generate && exec npx hexo server"]
