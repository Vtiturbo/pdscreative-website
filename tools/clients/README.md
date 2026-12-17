# Client dashboard data

`/client-login` shows each client their own dashboard. The data isn't in the page: it sits in `/c/<id>.json`, encrypted with that client's access code, so the files are safe in this public repo.

## Add or update a client
1. Copy `sample.json` to `private/<client-name>.json` (this folder is never committed) and fill in their numbers and their email (it pre-fills the enquiry form). Remove `"sample": true`.
2. Get a code: `python3 tools/clients/build.py --new-code`, and put it in the file's `"code"`.
3. Run `python3 tools/clients/build.py`, then commit and push `/c/`.
4. Send the client the code in their welcome email.

Keep a copy of each `private/*.json` somewhere private (not GitHub): without the code and the source file, a client's dashboard can't be rebuilt.

To lock a client out, delete their file from `/c/` and push.
