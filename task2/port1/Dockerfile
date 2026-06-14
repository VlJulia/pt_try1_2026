FROM etherpad/etherpad:1.7.5

RUN cd /opt/etherpad && \
npm install --no-save ep_pad-lister@1.1.0 && \
npm install --no-save ep_mypads@1.7.24 && \
npm cache clean --force

COPY init_pads/ /opt/init_pads/
COPY bot/bot.js /opt/init_pads/

COPY settings.json /opt/etherpad/

# ВСЕ ПЕЛОПАЧИВАЕМ КОЕ КАК
RUN find /opt/etherpad/node_modules/ -name "*.js" -exec sed -i -E 's/\?\.([a-zA-Z_0-9]+)/.\1/g' {} + 2>/dev/null || true
RUN find /opt/etherpad/node_modules/ -name "*.js" -exec sed -i 's/??/||/g' {} + 2>/dev/null || true
RUN find /opt/etherpad/node_modules/ -name "*.js" -exec sed -i "s/'util\/types'/'util'/g" {} + 2>/dev/null || true
RUN find /opt/etherpad/node_modules/ -name "*.js" -exec sed -i "s/globalThis/global/g" {} + 2>/dev/null || true
RUN sed -i '2i\global.crypto = require("crypto");' /opt/etherpad/src/node/server.js

RUN chmod +x /opt/init_pads/init.sh

ENTRYPOINT ["/bin/bash", "-c", "/opt/init_pads/init.sh & exec /opt/etherpad/bin/run.sh --root"]

