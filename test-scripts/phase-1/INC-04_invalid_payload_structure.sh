WEBHOOK_URL='http://localhost:5678/webhook-test/incident-intake'

OUT="test-results/phase-1/INC-04_invalid_payload_structure"

mkdir -p "$OUT"

{
    echo "Test ID: INC-04"
    echo "Scenario: Invalid Payload Structure"
    echo "Timestamp: $(date -Is)"
    echo "Payload: P4-INC-04-001"
    echo

    curl -sS \
        -X POST \
        -H "Content-Type: application/json" \
        --data-binary @test-payloads/phase-1/INC-04_invalid_payload_structure/INC-04-001.json \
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
