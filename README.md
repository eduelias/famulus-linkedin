# famulus-linkedin

LinkedIn posting plugin for [famulus](https://github.com/eduelias/famulus).

Adds one tool, `linkedin_post`, which publishes a post as you via LinkedIn's
official *Share on LinkedIn* API. **Always gated** — famulus shows you the text
and waits for YES.

> LinkedIn's API only allows **posting** on your behalf. It does not expose
> reading your feed, messages, or notifications — that's a platform limitation,
> not a famulus one.

## Install

```bash
# not on PyPI yet — install from git, alongside famulus
pip install "git+https://github.com/eduelias/famulus-linkedin"
```

## Authorize (one-time, re-run every ~60 days)

1. At [linkedin.com/developers](https://www.linkedin.com/developers): create an
   app, add the products **Share on LinkedIn** and **Sign In with LinkedIn
   using OpenID Connect**, and register the redirect URL
   `http://localhost:8765/cb`.
2. Run the browser consent flow:
   ```bash
   LINKEDIN_CLIENT_ID=... LINKEDIN_CLIENT_SECRET=... famulus-linkedin-auth
   ```
   It writes `linkedin_token.json`.
3. Copy `linkedin_token.json` into famulus's `data/` directory and restart.

LinkedIn access tokens last ~60 days with no self-serve refresh. When posting
starts failing with a 401, just re-run the command and copy the new token.

## License

Apache-2.0.
