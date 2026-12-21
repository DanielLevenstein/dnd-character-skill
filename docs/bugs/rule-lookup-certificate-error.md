# Rule lookups fail with a certificate error on macOS

**Environment limitation · Excluded from the skill bug count · December 21, 2026**

Every rule lookup made during the live creation runs failed, so the model described rules without checking them against the rules service. These runs cannot establish final skill performance with working lookups.

## Results

| Run | Version | Lookup result |
| --- | --- | --- |
| Inference, creation 1 | v0.2.2 | Certificate error |
| Inference, creation 2 | v0.2.2 | Certificate error |
| Performance, creation 1 | v0.2.2 | Certificate error |
| Performance, creation 2 | v0.2.2 | Certificate error |
| Performance, creation 3 | v0.2.2 | Certificate error |
| Performance, creation 1 | feature/new-year | Certificate error |

The other six creation runs made no lookup.

## Reproduce

From the skill directory, run

```sh
python3 scripts/dnd_api.py list subclasses
```

**Actual.** `API UNREACHABLE ... certificate verify failed: unable to get local issuer certificate`.

## Findings

- Python 3.11 here is the python.org build. It looks for certificates in `/Library/Frameworks/Python.framework/Versions/3.11/etc/openssl/cert.pem`, and that folder was empty at retest. The default SSL context loaded zero trusted CA certificates.
- The python.org installer normally includes `/Applications/Python 3.11/Install Certificates.command`, which installs them. It has not been run as part of this report.
- The script tells the model to fall back to a web search, but the test blocks web tools. In all four affected performance runs the model told the player the lookup had failed. In both affected inference runs the replies described the subclasses without mentioning the failure.

## Retest and interpretation

Both `list subclasses` and `class-level ranger 3` returned exit code 3 with the default interpreter. Setting `SSL_CERT_FILE` to the installed certifi bundle for the child process loaded 113 CA certificates. Both commands then returned valid data and exit code 0. Certificate verification remained enabled.

The inference runner at `ee003cf` counted attempts. Both optional lookup passes in the inference results correspond to failed requests. This scoring issue does not change the required score. Keep the original results as historical evidence and rerun both versions under the same verified environment before comparing performance.

## Checks before repeating the comparison

1. The command above returns subclasses on this Mac.
2. The test runner checks one lookup before starting and reports a setup problem separately from skill results.
3. When a lookup fails, the model tells the player which facts it could not check.
