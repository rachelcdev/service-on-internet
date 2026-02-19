from js import Response, fetch, JSON, Object
import json
from urllib.parse import urlparse, parse_qs

async def on_fetch(request, env):
    try:
        url_str = request.url
        parsed_url = urlparse(url_str)
        path = parsed_url.path
        method = request.method
        
        if method == "GET":
            if path == "/test-outbound":
                # Demonstration of making an external API call
                # We will POST some data to httpbin.org
                payload = {
                    "message": "Hello from Cloudflare Worker!",
                    "target": "connectorcredentials.googleapis.com"
                }
                
                # Create JS RequestInit object using a simpler approach if available, or just use a different test endpoint that accepts GET if POST is tricky.
                # Actually, let's verify if Object.fromEntries(Object.entries({...})) work as expected.
                # A simpler way to create a JS object from a Python dict in Pyodide is using `to_js` if available, or just `Object.fromEntries`.
                
                # Let's try a GET request first to rule out method issues.
                # api_resp = await fetch("https://httpbin.org/get")
                
                # Create JS RequestInit object robustly using JSON.parse
                opts_dict = {
                    "method": "POST",
                    "headers": {
                        "Content-Type": "application/json"
                    },
                    "body": json.dumps(payload)
                }
                opts = JSON.parse(json.dumps(opts_dict))

                # Using js.fetch to call external API
                api_resp = await fetch("https://httpbin.org/post", opts)
                
                if not api_resp.ok:
                    return Response.new(f"External API failed: {api_resp.status}", {"status": 502})
                
                # Get text/json from response
                text_resp = await api_resp.text()
                
                return Response.new(f"External API Success! Response from httpbin:\n{text_resp}", {"headers": {"Content-Type": "application/json"}})

            if path == "/ping":
                return Response.new(json.dumps({
                    "path": "/helloworld",
                    "message": "Hello, World!"
                }), {"headers": {"Content-Type": "application/json"}})
            
            if path.startswith("/setupConnector/"):
                parts = path.strip("/").split("/")
                if len(parts) < 2:
                     return Response.new("Invalid connector ID", {"status": 400})
                connector_id = parts[1]

                query_params = parse_qs(parsed_url.query)
                nonce = query_params.get("nonce", [None])[0]
                user_id = query_params.get("user_id", [None])[0]
                
                if not nonce:
                    return Response.new("use query parameter like ?nonce={...}")
                if not user_id:
                    return Response.new("use query parameter like ?user_id={...}")
                
                data = {"nonce": nonce, "user_id": user_id}
                await env.STATE.put(f"connector:{connector_id}", json.dumps(data))
                
                return Response.new(f"connector {connector_id} is set up with nonce {nonce} and user_id {user_id}")

            if path.startswith("/validateUserId/"):
                parts = path.strip("/").split("/")
                if len(parts) < 2:
                     return Response.new("Invalid connector ID", {"status": 400})
                connector_id = parts[1]

                query_params = parse_qs(parsed_url.query)
                consent_flow_state = query_params.get("consent_flow_state", [None])[0]
                
                if not consent_flow_state:
                    return Response.new("use query parameter like ?consent_flow_state={...}")
                
                val = await env.STATE.get(f"connector:{connector_id}")
                if not val:
                     return Response.new(f"no nonce/user_id for connector {connector_id}, use /setupConnector/")
                
                data = json.loads(val)
                nonce = data.get("nonce")
                user_id = data.get("user_id")
                
                resp_data = {
                    "url": f"connectorcredentials.googleapis.com/v1/{connector_id}/credentials:finalize",
                    "post_body": {
                        "consent_flow_state": consent_flow_state,
                        "user_id": user_id,
                        "nonce": nonce
                    }
                }
                return Response.new(json.dumps(resp_data), {"headers": {"Content-Type": "application/json"}})

            if path == "/" or path == "":
                 resp_data = {
                    "paths": ["/ping", "/setupConnector", "/validateUserId", "/test-outbound"],
                    "message": "Welcome to the test server on internet"
                }
                 return Response.new(json.dumps(resp_data), {"headers": {"Content-Type": "application/json"}})
        
        return Response.new("Not Found", {"status": 404})

    except Exception as e:
        import traceback
        return Response.new(f"Error: {str(e)}\n{traceback.format_exc()}", {"status": 500})
