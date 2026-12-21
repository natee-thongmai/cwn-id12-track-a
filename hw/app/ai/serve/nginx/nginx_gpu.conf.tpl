worker_processes auto;
pid /tmp/roadcount-nginx.pid;
events { worker_connections 1024; }
http {
    log_format hw '$request_id|$msec|$upstream_addr|$upstream_response_time|$request_time|$status|$request_method|$uri|@TAG@';
    include @AUTH_FILE@;
    upstream hw_ai {
        least_conn;
@UPSTREAMS@
    }
    server {
        listen 8080;
        client_max_body_size 32m;
        access_log @RESULTS@/serving/nginx_access.log hw;
        error_log @RESULTS@/serving/nginx_error.log warn;
        add_header X-Request-Id $request_id always;
        add_header X-Upstream $upstream_addr always;
        location / {
            if ($hw_auth_ok = 0) { return 401 '{"error":"unauthorized"}'; }
            proxy_pass http://hw_ai;
            proxy_http_version 1.1;
            proxy_set_header Connection "";
            proxy_set_header X-Request-Id $request_id;
            proxy_hide_header X-Request-Id;
            proxy_hide_header X-Upstream;
            proxy_next_upstream error timeout non_idempotent;
            proxy_connect_timeout 2s;
            proxy_send_timeout 65s;
            proxy_read_timeout 65s;
        }
    }
}
