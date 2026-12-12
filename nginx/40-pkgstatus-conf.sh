#!/bin/sh
# Runs from the nginx image's entrypoint before nginx starts; a failure here
# stops the container.
exec python3 /opt/pkgstatus/gen_nginx_conf.py \
	/etc/pkgstatus/servers.txt /etc/nginx/conf.d/default.conf
