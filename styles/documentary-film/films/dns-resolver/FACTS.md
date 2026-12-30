# Facts: how a web page finds its way

Each claim of the film, with its source. The sources were read on 2026-12-30. The film
shows only these facts.

## Claims

| # | Claim in the film | Source |
|---|---|---|
| 1 | The network needs an address, and a name gives it. | RFC 1034, 2.4: "queries for address resources return Internet host addresses" |
| 2 | A resolver is a program that finds answers. | RFC 1034, 2.4: "RESOLVERS are programs that extract information from name servers in response to client requests" |
| 3 | The browser does not do this work itself. | RFC 1034, 5.3.1 (stub resolvers); RFC 9499, 6 (stub resolver, recursive resolver) |
| 4 | The resolver looks at its own copies first. | RFC 1034, 5.3.3, step 1 |
| 5 | A server that does not know the answer points to a closer server. | RFC 1034, 5.3.3, step 4b: "a better delegation to other servers" |
| 6 | Each answer goes back to the resolver, and the resolver asks the next server. | RFC 1034, 5.3.3, steps 2 to 4; RFC 9499, 6 (iterative mode) |
| 7 | With no better knowledge, the resolver starts at the root servers. | RFC 1034, 5.3.3: root servers "provide eventual access to all of the domain space" |
| 8 | The root servers have 13 names. | IANA, Root Servers: "configured in the DNS root zone as 13 named authorities" |
| 9 | The last server has the authority for the record. | RFC 1034, 2.4 (authority, zones) |
| 10 | The answer has a time to live, in seconds. The administrator of the zone sets it. | RFC 1034, 3.6; RFC 1035, 3.2.1 |
| 11 | The resolver keeps the answer, and uses the copy during that time. | RFC 1034, 5.3.3, step 4a and step 1 |
| 12 | A copy can be old until the time ends. | RFC 1034, 3.6: make the time shorter before a change "to minimize inconsistency during the change" |
| 13 | At zero, the resolver discards the copy and asks again. | RFC 1034, 3.6: "how long a RR can be cached before it should be discarded" |

## Numbers

| Number | Kind | Source |
|---|---|---|
| 13 names of root servers | Real | IANA, Root Servers |
| 4 questions, then 1 | Count of the messages in this example: one from the browser, three from the resolver; then one from the browser | Follows from RFC 1034, 5.3.3 |
| 3,600 s | Example value | None |
| Time on the dial | Example. It runs faster than real time | None |
| Speed in milliseconds | **Not measured.** The film gives no speed | None |

## The case is an example

- `www.example.com`: reserved for examples (RFC 2606, 3).
- `192.0.2.10` and `192.0.2.20`: documentation addresses (RFC 5737, 3).
- We did not send these queries to real servers.

## What the film makes simple

- One object travels. In the protocol, each step is a new message, and the resolver sends
  the same question each time.
- The cache is empty at the start. A resolver in use frequently knows the `.com` servers
  already, and then it does not ask a root server.
- The film has one tower for the root, one hall for `.com`, and one house for
  `example.com`. Each of them is a group of servers.
- The last question goes directly to the `example.com` server. This is correct when the
  resolver still has a copy of the way to that server (RFC 1034, 5.3.3, step 2).
- Browsers and operating systems can also keep copies. The film does not show this.
- A resolver can keep a copy for less time than the time to live (RFC 2181, 8).
- A resolver can give an old answer after the time ends when it cannot reach the servers
  (RFC 8767). The film does not show this.
- No DNSSEC, no aliases (CNAME), no IPv6, and no failures.

## Sources

- RFC 1034: <https://www.rfc-editor.org/rfc/rfc1034>
- RFC 1035: <https://www.rfc-editor.org/rfc/rfc1035>
- RFC 2181: <https://www.rfc-editor.org/rfc/rfc2181>
- RFC 2606: <https://www.rfc-editor.org/rfc/rfc2606>
- RFC 5737: <https://www.rfc-editor.org/rfc/rfc5737>
- RFC 8767: <https://www.rfc-editor.org/rfc/rfc8767>
- RFC 9499: <https://www.rfc-editor.org/rfc/rfc9499>
- IANA, Root Servers: <https://www.iana.org/domains/root/servers>
