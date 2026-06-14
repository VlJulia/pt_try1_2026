
local jwt = require("resty.jwt")
local cjson = require("cjson")

local access_token = ngx.var.cookie_access_token
local need_refresh = false


if not access_token or access_token == "" then
    ngx.exit(ngx.HTTP_UNAUTHORIZED)
end

local secret = os.getenv("JWT_KEY")
if not secret then
    ngx.exit(ngx.HTTP_INTERNAL_SERVER_ERROR)
end

local jwt_obj = jwt:verify(secret, access_token)

if not jwt_obj.verified then
    if jwt_obj.reason and string.find(jwt_obj.reason, "expired") then
        need_refresh = true
    else
        ngx.exit(ngx.HTTP_UNAUTHORIZED)
    end
end

if not need_refresh then
    local payload = jwt_obj.payload
    if not payload or not payload.task_id then
        ngx.exit(ngx.HTTP_UNAUTHORIZED)
    end

    local token_task_id = tostring(payload.task_id)
    local current_task = ngx.var.task_id

    if token_task_id ~= current_task then
        ngx.exit(ngx.HTTP_UNAUTHORIZED)
    end
end


if need_refresh then
    local refresh_token = ngx.var.cookie_refresh_token

    
    if not refresh_token or refresh_token == "" then

        ngx.exit(ngx.HTTP_UNAUTHORIZED)
    end

    local body_data = { refresh_token = refresh_token }
    local safe_body = cjson.encode(body_data)   

    local result = ngx.location.capture("/core_backend_api", {
        method = ngx.HTTP_POST,
        body = safe_body,
        headers = { ["Content-Type"] = "application/json" }
    })

    if result.status == ngx.HTTP_OK then
        if result.headers["Set-Cookie"] then
            ngx.header["Set-Cookie"] = result.headers["Set-Cookie"]
        end
    else
        ngx.exit(ngx.HTTP_UNAUTHORIZED)
    end
end


ngx.status = 200
ngx.say("OK")
return ngx.exit(200)