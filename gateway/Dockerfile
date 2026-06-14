FROM openresty/openresty:alpine-fat


RUN luarocks install lua-resty-jwt

COPY --from=pentest-b-f-first-pt-container:latest first_pt_config/first_pt_config/staticfiles /static/block1
COPY --from=pentest-b-f-fifth-pt-container:latest fifth_pt/staticfiles /static/block3
COPY --from=pentest-b-f-login-container:latest /app/enter_pr/staticfiles /static/login
#COPY nginx.conf /etc/nginx/nginx.conf
COPY nginx.conf /usr/local/openresty/nginx/conf/nginx.conf

RUN mkdir -p /lua-resty-jwt
COPY jwt.lua /lua-resty-jwt/jwt.lua

#RUN addgroup -g 2000 usergroup \
#    && adduser -u 2000 -G usergroup -D -m user


#RUN chown -R user:usergroup   /var/cache/nginx

#USER user

