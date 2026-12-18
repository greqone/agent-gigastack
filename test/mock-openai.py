import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
LOG = sys.stdout
REPLY = "PONG-MOCK"
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def _json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def _sse_start(self):
        self.send_response(200); self.send_header('Content-Type','text/event-stream'); self.send_header('Cache-Control','no-cache'); self.send_header('Connection','close'); self.end_headers()
    def _ev(self, data, event=None):
        s = (f"event: {event}\n" if event else "") + "data: " + (data if isinstance(data,str) else json.dumps(data)) + "\n\n"
        self.wfile.write(s.encode()); self.wfile.flush()
    def do_GET(self):
        LOG.write(f"GET {self.path} auth={self.headers.get('Authorization','')[:20]}\n"); LOG.flush()
        if self.path.rstrip('/').endswith('/models'):
            return self._json(200, {"object":"list","data":[{"id":"mock-model","object":"model","owned_by":"mock"}]})
        self._json(404, {"error":"nf"})
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0); body = json.loads(self.rfile.read(n) or b'{}')
        LOG.write(f"POST {self.path} model={body.get('model')} stream={body.get('stream')} auth={self.headers.get('Authorization','')[:20]} xkey={self.headers.get('x-api-key','')[:12]}\n"); LOG.flush()
        p = self.path
        if p.endswith('/chat/completions'):
            if body.get('stream'):
                self._sse_start()
                base = {"id":"c1","object":"chat.completion.chunk","created":int(time.time()),"model":body.get('model')}
                self._ev({**base,"choices":[{"index":0,"delta":{"role":"assistant","content":REPLY},"finish_reason":None}]})
                self._ev({**base,"choices":[{"index":0,"delta":{},"finish_reason":"stop"}],"usage":{"prompt_tokens":5,"completion_tokens":2,"total_tokens":7}})
                self._ev("[DONE]"); self.close_connection = True; return
            return self._json(200, {"id":"c1","object":"chat.completion","created":int(time.time()),"model":body.get('model'),"choices":[{"index":0,"message":{"role":"assistant","content":REPLY},"finish_reason":"stop"}],"usage":{"prompt_tokens":5,"completion_tokens":2,"total_tokens":7}})
        if p.endswith('/responses'):
            rid="resp_1"; mid="msg_1"; model=body.get('model')
            resp={"id":rid,"object":"response","created_at":int(time.time()),"status":"in_progress","model":model,"output":[]}
            item={"id":mid,"type":"message","role":"assistant","status":"completed","content":[{"type":"output_text","text":REPLY,"annotations":[]}]}
            done={**resp,"status":"completed","output":[item],"usage":{"input_tokens":5,"output_tokens":2,"total_tokens":7,"input_tokens_details":{"cached_tokens":0},"output_tokens_details":{"reasoning_tokens":0}}}
            if not body.get('stream'): return self._json(200, done)
            self._sse_start()
            self._ev({"type":"response.created","response":resp},"response.created")
            self._ev({"type":"response.output_item.added","output_index":0,"item":{**item,"status":"in_progress","content":[]}},"response.output_item.added")
            self._ev({"type":"response.content_part.added","item_id":mid,"output_index":0,"content_index":0,"part":{"type":"output_text","text":"","annotations":[]}},"response.content_part.added")
            self._ev({"type":"response.output_text.delta","item_id":mid,"output_index":0,"content_index":0,"delta":REPLY},"response.output_text.delta")
            self._ev({"type":"response.output_text.done","item_id":mid,"output_index":0,"content_index":0,"text":REPLY},"response.output_text.done")
            self._ev({"type":"response.output_item.done","output_index":0,"item":item},"response.output_item.done")
            self._ev({"type":"response.completed","response":done},"response.completed")
            self.close_connection = True; return
        self._json(404, {"error":"nf "+p})
ThreadingHTTPServer(("0.0.0.0", int(sys.argv[1]) if len(sys.argv)>1 else 18080), H).serve_forever()
