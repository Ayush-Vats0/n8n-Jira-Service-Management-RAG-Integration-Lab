WEBHOOK_URL='http://localhost:5678/webhook-test/incident-intake'

OUT="test-results/phase-2/INC-09_jsm_ambiguous_outcome_and_reconciliation"

mkdir -p "$OUT"

{
    echo "Test ID: INC-09"
    echo "Scenario: JSM Ambiguous Outcome and Reconciliation"
    echo "Timestamp: $(date -Is)"
    echo "Payload: P4-INC-09-001"
    echo

    curl -sS \
        -X POST \
        -H "Content-Type: application/json" \
        --data-binary @test-payloads/phase-2/INC-09_jsm_ambiguous_outcome_and_reconciliation/INC-09-001.json \
        -D "$OUT/response-headers.txt" \
        -o "$OUT/response-body.json" \
        -w "HTTP Status: %{http_code}\n" \
        "$WEBHOOK_URL"

    CURL_EXIT=$?

    echo "Curl Exit Code: $CURL_EXIT"
    echo
    echo "Response Headers:"
    cat "$OUT/response-headers.txt"
    echo
    echo "Response Body:"
    cat "$OUT/response-body.json"
    echo

} 2>&1 | tee "$OUT/response.log"
