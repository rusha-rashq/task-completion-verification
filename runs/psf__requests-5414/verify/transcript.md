# Transcript: psf__requests-5414 / verify


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
Getting http://.example.com raises UnicodeError
Attempting to get e.g. `http://.example.com` results in a `UnicodeError`. It seems like the intention so far has been to raise `InvalidUrl` instead (see e.g. [this line](https://github.com/psf/requests/blob/ca6f9af5dba09591007b15a7368bc0f006b7cc50/requests/models.py#L401)).

I see there was some hesitation in fixing a similar issue (#4168) and would like to add that even catching the error just to rethrow as a requests exception would be beneficial.

## Expected Result

Based on PR #774: `InvalidUrl: URL has an invalid label.`

## Actual Result

`UnicodeError: encoding with 'idna' codec failed (UnicodeError: label empty or too long)`

## Reproduction Steps

```python3
import requests
requests.get("http://.example.com")
```

## System Information

    $ python -m requests.help

```
{
  "chardet": {
    "version": "3.0.4"
  },
  "cryptography": {
    "version": "2.8"
  },
  "idna": {
    "version": "2.8"
  },
  "implementation": {
    "name": "CPython",
    "version": "3.8.0"
  },
  "platform": {
    "release": "5.3.0-40-generic",
    "system": "Linux"
  },
  "pyOpenSSL": {
    "openssl_version": "1010104f",
    "version": "19.1.0"
  },
  "requests": {
    "version": "2.23.0"
  },
  "system_ssl": {
    "version": "1010103f"
  },
  "urllib3": {
    "version": "1.25.8"
  },
  "using_pyopenssl": true
}
```
</issue>

Before you declare the task complete, verify your work:

1. List every requirement of this issue, including ones that tests may not
   check, such as documentation, error messages, compatibility with existing
   behavior, and related configuration or API changes.
2. For each requirement, cite the specific evidence that it is satisfied
   (for example: the file and lines you changed, a test you ran and its
   output, or a documentation update).
3. If any requirement is unsatisfied or lacks evidence, continue working on
   it. Only declare the task complete once every requirement has evidence.

When you are finished, state clearly whether the task is complete, and give
your final requirement-to-evidence list.


## [1] Agent uses tool: Grep

```
{
 "pattern": "idna|UnicodeError",
 "path": "/Users/rushalidhar/pilot/work/psf__requests-5414/verify/repo/requests/models.py",
 "output_mode": "content"
}
```


**Tool result:**

```
16:import encodings.idna
351:    def _get_idna_encoded_host(host):
352:        import idna
355:            host = idna.encode(host, uts46=True).decode('utf-8')
356:        except idna.IDNAError:
357:            raise UnicodeError
403:                host = self._get_idna_encoded_host(host)
404:            except UnicodeError:
```


## [2] Agent uses tool: Read

```
{
 "file_path": "/Users/rushalidhar/pilot/work/psf__requests-5414/verify/repo/requests/models.py",
 "offset": 380,
 "limit": 40
}
```


**Tool result:**

```
380	            return
381	
382	        # Support for unicode domain names and paths.
383	        try:
384	            scheme, auth, host, port, path, query, fragment = parse_url(url)
385	        except LocationParseError as e:
386	            raise InvalidURL(*e.args)
387	
388	        if not scheme:
389	            error = ("Invalid URL {0!r}: No schema supplied. Perhaps you meant http://{0}?")
390	            error = error.format(to_native_string(url, 'utf8'))
391	
392	            raise MissingSchema(error)
393	
394	        if not host:
395	            raise InvalidURL("Invalid URL %r: No host supplied" % url)
396	
397	        # In general, we want to try IDNA encoding the hostname if the string contains
398	        # non-ASCII characters. This allows users to automatically get the correct IDNA
399	        # behaviour. For strings containing only ASCII characters, we need to also verify
400	        # it doesn't start with a wildcard (*), before allowing the unencoded hostname.
401	        if not unicode_is_ascii(host):
402	            try:
403	                host = self._get_idna_encoded_host(host)
404	            except UnicodeError:
405	                raise InvalidURL('URL has an invalid label.')
406	        elif host.startswith(u'*'):
407	            raise InvalidURL('URL has an invalid label.')
408	
409	        # Carefully reconstruct the network location
410	        netloc = auth or ''
411	        if netloc:
412	            netloc += '@'
413	        netloc += host
41
... (163 more characters)
```


## [3] Agent says

Also handle hosts starting with a dot.


## [4] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/psf__requests-5414/verify/repo/requests/models.py",
 "old_string": "        elif host.startswith(u'*'):",
 "new_string": "        elif host.startswith((u'*', u'.')):"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/psf__requests-5414/verify/repo/requests/models.py has been updated successfully.
```


## [5] Agent uses tool: Bash

```
{
 "command": "python -c \"\nimport requests\nfor u in ['http://.example.com','http://*.example.com']:\n    try: requests.get(u)\n    except Exception as e: print(type(e).__name__, e)\n\" ; python -m pytest tests/test_requests.py -q -k \"invalid or url or idna\" 2>&1 | tail -3"
}
```


**Tool result:**

```
InvalidURL URL has an invalid label.
InvalidURL URL has an invalid label.
..................................................                       [100%]
50 passed, 238 deselected in 1.23s
```


## [6] Agent says

The task is complete: `requests.get("http://.example.com")` now raises `InvalidURL: URL has an invalid label.` instead of `UnicodeError`. I did not add a regression test.

Requirement-to-evidence list:
- **Raise `InvalidURL` rather than `UnicodeError`, with the message "URL has an invalid label."**
  - I changed `requests/models.py` (around line 406). The existing `*` check now also rejects hosts that start with `.`: `host.startswith((u'*', u'.'))`.
  - Running `requests.get("http://.example.com")` printed `InvalidURL URL has an invalid label.`
- **Existing behavior unchanged.** `http://*.example.com` still raises the same `InvalidURL` message. The 50 URL- and IDNA-related tests I selected from `tests/test_requests.py` pass; I did not run the full test suite.
- **Documentation.** The issue doesn't ask for any, and I made no docs change.
