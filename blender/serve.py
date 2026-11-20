import http.server, functools, sys, os
H = http.server.SimpleHTTPRequestHandler
H.extensions_map.update({'.js': 'application/javascript', '.mjs': 'application/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.mp4': 'video/mp4'})
d = sys.argv[1] if len(sys.argv) > 1 else 'web'
http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(H, directory=d)).serve_forever()
