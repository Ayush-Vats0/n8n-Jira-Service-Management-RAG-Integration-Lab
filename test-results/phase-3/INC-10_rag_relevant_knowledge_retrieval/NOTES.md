- This is test took 2 attempts. The issues was in the `IF - Is Incident Request?` node. The earlier condition was wrong. The IF node originally use
`{{ $json.idempotency.request_type }}` with the operator is equal to and comparison value 8.
The initial attempt to normalize the value using String() while retaining the equality operator did not resolve the issue.
The condition was therefore revised to use an explicit Boolean expression:` {{ String($json.idempotency?.request_type) === '8' }}`,
with the IF operator set to is true. This ensures that request type 8 follows the incident path and invokes RAG, while request type 2 follows the False branch
and bypasses RAG as intended by the architecture.

- A 4th test was conducted to test the RAG integration because a RAG filter was applied before `INC-11_rag_no_match_weak_match_behaviour` test to stregthen
the output of the RAG knowledge retrieval. The scenario was executed after implementing the RAG relevance threshold (0.60) to verify that only sufficiently
relevant KB references are retained. It was verified that the filtered references were correctly propagated through the incident workflow and
included in the JSM notification email. The RAG filtering did not disrupt incident classification, JSM ticket creation, or email delivery,
preserving the advisory-only role of RAG.
