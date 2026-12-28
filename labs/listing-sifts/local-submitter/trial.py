"""Plan a public form, or rehearse against a disposable SIFTS campaign and local receiver."""
import argparse
from email.parser import BytesParser
from email.policy import default
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
from time import monotonic
from urllib.parse import urlsplit
from urllib.request import build_opener, ProxyHandler, Request
import uuid

import draw
import plan

HERE = Path(__file__).resolve().parent
FORM = """<!doctype html><title>Local test</title>
<form id="trial" method="post" enctype="multipart/form-data">
<label>First Name<input name="first" required></label>
<label>Last Name<input name="last" required></label>
<label>Email<input name="email" type="email" required></label>
<label>Country<select name="country" required><option></option><option>United States</option></select></label>
<label>Resume<input name="resume" type="file" required></label>
</form>"""
EXPECTED = ['first', 'last', 'email', 'country', 'resume']


class Receiver(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        if self.path != self.server.path:
            return self.send_error(404)
        self.reply(self.server.form if self.server.ambiguous else self.server.receipt or self.server.form)

    def do_POST(self):
        if self.path != self.server.path or self.server.receipt:
            return self.send_error(409)
        n = int(self.headers.get('Content-Length', 0))
        if not 0 < n < 65536:
            return self.send_error(400)
        parts = BytesParser(policy=default).parsebytes(self.headers.as_bytes() + self.rfile.read(n))
        actual = [(part.get_param('name', header='content-disposition'), part.get_filename(),
                   part.get_payload(decode=True)) for part in parts.iter_parts()]
        expected = [(k, None, plan.FACTS[k].encode()) for k in EXPECTED[:-1]]
        expected.append(('resume', plan.FACTS['resume'], self.server.attachment))
        if actual != expected:
            return self.send_error(422)
        self.server.receipt = 'Local test receipt ' + uuid.uuid4().hex
        self.reply(self.server.receipt)


def run_browser(lib, host, skill, args):
    body = dict(skillRef=f'{host}/{skill}', skillPath=str(HERE / (skill + '.tcl')),
                libDir=str(lib), argsJson=json.dumps(args))
    req = Request('http://127.0.0.1:11402/run', json.dumps(body).encode(),
                  {'Content-Type': 'application/json'})
    with build_opener(ProxyHandler({})).open(req, timeout=150) as reply:
        result = json.load(reply)
    if not result.get('result') or result.get('fault'):
        raise RuntimeError(result)
    return json.loads(result['result'])


def rehearse(args, root):
    with ThreadingHTTPServer(('127.0.0.1', 0), Receiver) as server:
        server.path = '/' + uuid.uuid4().hex
        server.receipt = None
        server.ambiguous = args.ambiguous
        server.form = FORM
        if args.consent:
            server.form = FORM.replace('</form>', '<label>Agreement to arbitrate<input type="checkbox" name="agreement" required></label></form>')
        url = f'http://127.0.0.1:{server.server_port}{server.path}'
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            config, work, env, mark = draw.draw(root, url)
            server.attachment = Path(mark['file']).read_bytes()
            html = subprocess.check_output([args.serialiser, '--dump', url], timeout=150)
            steps = decide(args, plan.fields(html))
            unresolved = [x['label'] for x in steps if x['action'] == 'hold']
            note = 'Needs review: ' + (', '.join(unresolved) or 'changed fields')
            outcome = 'held'
            if [x['key'] for x in steps] == EXPECTED and all(x['action'] in ('fill', 'attach') for x in steps):
                data = Path(mark['file']).read_bytes()
                if sha256(data).hexdigest() != mark['sha256']:
                    raise ValueError('Attachment changed')
                values = [dict(key=x['key'], value=plan.FACTS[x['key']]) for x in steps]
                lib = args.serialiser.parent.parent / 'lib'
                payload = dict(url=url, values=values, text=data.decode())
                reads = run_browser(lib, '127.0.0.1', 'pub-rehearse', [url, json.dumps(payload)])
                if server.receipt and reads == [server.receipt, server.receipt]:
                    outcome, note = 'sent', server.receipt
                else:
                    note = 'Unconfirmed local receipt, check before retrying'
            if args.consent and (server.receipt or 'Agreement to arbitrate' not in unresolved):
                raise RuntimeError('Consent was not held before the POST')
            draw.record(config, work, env, mark, steps, outcome, note)
            print(outcome, note)
            if args.ambiguous and not server.receipt:
                raise RuntimeError('Test did not reach the receiver')
            if outcome != ('held' if args.consent or args.ambiguous else 'sent'):
                raise RuntimeError('Unexpected trial outcome')
        finally:
            server.shutdown()


def decide(args, form):
    keys = plan.suggest(args.model, args.cli, form, args.sycl)
    steps = plan.validate(form, keys)
    print(json.dumps(steps, indent=2), flush=True)
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serialiser', required=True, type=lambda s: Path(s).resolve(strict=True))
    parser.add_argument('--model', required=True)
    parser.add_argument('--cli', default='llama-cli')
    parser.add_argument('--sycl', action='store_true')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--inspect', metavar='URL')
    mode.add_argument('--rehearse', action='store_true')
    mode.add_argument('--consent', action='store_true')
    mode.add_argument('--ambiguous', action='store_true')
    mode.add_argument('--inspect-draw', nargs=2, metavar=('CONFIG', 'ID'))
    args = parser.parse_args()
    start = monotonic()
    if args.inspect_draw:
        args.inspect = draw.inspect_draw(*args.inspect_draw)
    if args.inspect is not None:
        u = urlsplit(args.inspect)
        if u.scheme != 'https' or u.netloc not in ('jobs.ashbyhq.com', 'job-boards.greenhouse.io'):
            parser.error('Expected an HTTPS application on a supported host')
        html = run_browser(args.serialiser.parent.parent / 'lib', u.netloc, 'pub-form', [args.inspect])
        decide(args, plan.fields(html))
    else:
        with tempfile.TemporaryDirectory() as root:
            rehearse(args, Path(root))
    print(f'{monotonic()-start:.1f} seconds', file=sys.stderr)


if __name__ == '__main__':
    main()
