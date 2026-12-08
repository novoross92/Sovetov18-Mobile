# Sovetov18-Mobile

HOME 10.13 public client. Login is disabled on Pages; full accounts require a separate trusted HTTPS backend. Never upload actual floor plans, databases, keys, passwords or task files here.

Quality checks: `.github/workflows/mobile-quality.yml` (CodeQL, Semgrep CE, Gitleaks, Playwright Chromium/WebKit, Lighthouse, ZAP baseline). All scans use only the public client or a synthetic local fixture. No scans of production and no secrets in CI. Reports are available in Actions; configured does not mean passed. Go server and desktop launcher are checked locally because they are not in this public repository.
