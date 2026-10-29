import json
from http.server import HTTPServer, BaseHTTPRequestHandler

class ReportReceiverHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)

        try:
            report = json.loads(post_data.decode('utf-8'))
            
            # test-report.json file mein result write kar rahe hain
            with open('test-report.json', 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=4)

            print(" Received and updated test-report.json successfully!")
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'message': 'Report received successfully'}).encode('utf-8'))

        except Exception as e:
            print(f" Error processing report: {e}")
            self.send_response(400)
            self.end_headers()

def run(server_class=HTTPServer, handler_class=ReportReceiverHandler, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f" Local HTTP Receiver running on port {port}...")
    httpd.serve_forever()

if __name__ == '__main__':
    run()