FROM node:22-alpine@sha256:9b3daf9d7e9859e656fbee474011092d9235b866b0f845f6da7134b799d05518

WORKDIR /app
ENV NODE_ENV=production \
    APP_ENV=production \
    PORT=8080

COPY --chown=node:node package.json server.js ./

USER node
EXPOSE 8080

HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:8080/healthz').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"

CMD ["node", "server.js"]
