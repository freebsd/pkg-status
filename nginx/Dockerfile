# Front of the stack: serves each poudriere at /<server>/ and sends everything
# else to the web app. The config is generated from the servers file mounted
# at /etc/pkgstatus/servers.txt each time the container starts.
FROM nginx:stable-alpine

RUN apk add --no-cache python3

COPY servers.py gen_nginx_conf.py /opt/pkgstatus/
COPY nginx/40-pkgstatus-conf.sh /docker-entrypoint.d/

EXPOSE 80
