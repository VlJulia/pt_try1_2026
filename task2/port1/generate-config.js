const fs = require("fs");

let config = fs.readFileSync(
  "/opt/etherpad/settings.json",
  "utf8"
);

config = config.replace(
  "${ADMIN_PASSWORD}",
  process.env.ADMIN_PASSWORD
);

config = config.replace(
  "${USER_PASSWORD}",
  process.env.USER_PASSWORD
);

fs.writeFileSync(
  "/opt/etherpad/settings.json",
  config
);